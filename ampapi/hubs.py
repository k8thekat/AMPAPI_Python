"""Copyright (C) 2021-2026 Katelynn Cadwallader.

This file is part of AMPAPI_Python.

AMPAPI_Python is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3, or (at your option)
any later version.

AMPAPI_Python is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public
License for more details.

You should have received a copy of the GNU General Public License
along with AMPAPI_Python; see the file COPYING.  If not, write to the Free
Software Foundation, 51 Franklin Street - Fifth Floor, Boston, MA
02110-1301, USA.
"""

from __future__ import annotations

import asyncio
import contextlib
import functools
import json
import logging
from collections import deque
from datetime import datetime
from typing import TYPE_CHECKING, Any, ClassVar, Literal, Optional, Self, Union, overload

from aiohttp import ClientError, WSMsgType

from ._enums import MigrationStatus
from .errors import (
    AMPAPIHubError,
    AMPAPILoginError,
    AMPAPIPanelVersionError,
    AMPAPIPasskeyRequiredError,
    AMPAPIPasswordChangeRequiredError,
    AMPAPIRequestError,
)
from .objects import (
    AMPObject,
    ConsoleLine,
    LifecycleEvent,
    NetworkStatus,
    RunningTask,
    ScheduleExecution,
    ShardMetrics,
    ShardMigration,
    ShardPlayer,
    ShardSnapshots,
    ShardStatus,
    SpirePresence,
    SpireStatus,
)

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Awaitable, Callable, Collection
    from types import TracebackType

    from aiohttp import ClientWebSocketResponse

    from ._enums import ShardState, TaskState
    from .panel import Panel
    from .session import Session, TokenSession
    from .spires import Spire

__all__ = (
    "Hub",
    "HubConnection",
    "HubEvent",
    "HubStream",
    "ShardSocket",
    "SpireSocket",
    "TasksSocket",
)

LOGGER: logging.Logger = logging.getLogger(__name__)

# SignalR ends each JSON frame with this record separator. A WebSocket message can hold several frames.
RECORD_SEPARATOR: str = "\x1e"
# The `Migration` statuses a move ends on. AMP drops a moved shard's joins (U29a). We join the shard again then.
MOVE_ENDED: frozenset[MigrationStatus] = frozenset((MigrationStatus.awaiting_cleanup, MigrationStatus.complete, MigrationStatus.failed))
# The login failures that end the socket, because a reconnect can't get past them by trying again.
LOGIN_REFUSALS: tuple[type[Exception], ...] = (
    AMPAPILoginError,
    AMPAPIPanelVersionError,
    AMPAPIPasskeyRequiredError,
    AMPAPIPasswordChangeRequiredError,
)

type HubEvent = Literal[
    "console",
    "state",
    "lifecycle",
    "metrics",
    "players",
    "player_joined",
    "player_left",
    "migration",
    "snapshot",
    "schedule_run",
    "spire_state",
    "spire_presence",
    "network_status",
    "task",
]
type Level = Literal["shard", "spire", "panel"]

# Each event and the objects it can be heard on. The overloads on `Hub` repeat the names for pyright.
EVENTS: dict[str, frozenset[Level]] = {
    "console": frozenset(("shard", "spire", "panel")),
    "state": frozenset(("shard", "spire", "panel")),
    "lifecycle": frozenset(("shard", "spire", "panel")),
    "metrics": frozenset(("shard", "spire", "panel")),
    "players": frozenset(("shard", "spire", "panel")),
    "player_joined": frozenset(("shard", "spire", "panel")),
    "player_left": frozenset(("shard", "spire", "panel")),
    "migration": frozenset(("shard", "spire", "panel")),
    "snapshot": frozenset(("shard", "spire", "panel")),
    "schedule_run": frozenset(("shard", "spire", "panel")),
    "spire_state": frozenset(("spire", "panel")),
    "spire_presence": frozenset(("spire", "panel")),
    "network_status": frozenset(("panel",)),
    "task": frozenset(("shard", "spire", "panel")),
}
# The hub socket each event comes on.
EVENT_HUBS: dict[str, str] = {
    **dict.fromkeys(EVENTS, "shard"),
    "spire_state": "spire",
    "spire_presence": "spire",
    "network_status": "spire",
    "task": "tasks",
}
# The events whose data carries a status `wait_for` can select on, and the field that holds it.
STATUS_FIELDS: dict[str, str] = {"state": "status", "migration": "status", "task": "state"}
# The shard events AMP sends only for a shard the socket has joined. `state` reaches any shard socket without a join.
JOINED_SHARD_EVENTS: frozenset[str] = frozenset(
    ("console", "lifecycle", "metrics", "players", "player_joined", "player_left", "migration", "snapshot", "schedule_run"),
)

# Each `/hubs/shard` target: our name for it, the argument that holds the payload, the object it becomes, and the
# argument that holds its shard ID. `Lifecycle` carries its shard ID in its payload.
SHARD_TARGETS: dict[str, tuple[str, int, type[AMPObject[Any]], Optional[int]]] = {
    "ConsoleLine": ("console", 1, ConsoleLine, 0),
    "Lifecycle": ("lifecycle", 0, LifecycleEvent, None),
    "Metrics": ("metrics", 1, ShardMetrics, 0),
    "Migration": ("migration", 1, ShardMigration, 0),
    "ScheduleRun": ("schedule_run", 1, ScheduleExecution, 0),
    "ShardStateChanged": ("state", 2, ShardStatus, 1),
    "Snapshot": ("snapshot", 1, ShardSnapshots, 0),
    "UserJoined": ("player_joined", 1, ShardPlayer, 0),
    "UserLeft": ("player_left", 1, ShardPlayer, 0),
    "UserRoster": ("players", 1, ShardPlayer, 0),
}


class _LoggedOutError(ConnectionError):
    """The socket stops because a logout landed while the socket was connecting."""


class HubConnection:
    """One WebSocket, a hub socket, to one of AMP's SignalR hubs, kept open until :meth:`stop` or a logout.

    The :class:`Panel` makes and runs each hub socket, see :class:`Hub`.

    - The socket connects with a hub token from the panel's :class:`Session` or :class:`TokenSession`.
    - The socket sends each join the socket holds again on each connect.
    - The socket connects again after a drop, until :meth:`stop` or a logout.

    AMP's hubs are its SignalR endpoints, ``/hubs/shard``, ``/hubs/spire`` and ``/hubs/tasks``. A join, eg.
    ``"JoinShard"``, subscribes the socket to a single shard's or spire's events. AMP sends ``"state"``,
    ``"spire_presence"`` and ``"task"`` events without a join.

    .. note::
        The panel sends the joins that its listeners, streams and `wait_for` calls need. Code that uses live events
        doesn't call :meth:`join` or :meth:`leave` itself, see :class:`Hub`.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    panel : :class:`Panel`
        The panel the socket gets its hub token through and hands its events to.

    Attributes
    ----------
    hub : :class:`str`
        The hub, ``"shard"``, ``"spire"`` or ``"tasks"``.
    joins : list[tuple[:class:`str`, list[Any]]]
        The joins this socket holds, sent again on each connect, eg. ``[("JoinShard", [tenant_id, shard_id])]``.
    panel : :class:`Panel`
        The panel this connection belongs to.
    session : Union[:class:`Session`, :class:`TokenSession`]
        The panel's session.

    """

    hub: ClassVar[str]
    joins: list[tuple[str, list[Any]]]
    panel: Panel
    session: Union[Session, TokenSession]
    # The open WebSocket, `None` before the first connect.
    _socket: Optional[ClientWebSocketResponse]
    # The task reading the open socket's frames, done once the socket closes.
    _reader: Optional[asyncio.Task[None]]
    # The task running `_reconnect_loop`, done once the connection has ended.
    _runner: Optional[asyncio.Task[None]]
    # The invocations waiting for AMP's reply, by invocation ID.
    _pending: dict[str, asyncio.Future[Any]]
    # How many invocations we've sent, which gives the next invocation its ID.
    _invocations: int
    # If `stop` was called. The connection doesn't open again after it.
    _stopping: bool

    # The delays before each try to connect again. Past the end, the last one repeats.
    _reconnect_delays: ClassVar[tuple[int, ...]] = (1, 2, 4, 8, 8)
    # A socket silent for this long has dropped. AMP pings every 15 seconds.
    _silence_limit: ClassVar[float] = 45.0
    _invoke_timeout: ClassVar[float] = 15.0

    def __init__(self, panel: Panel) -> None:  # noqa: D107
        self.panel = panel
        self.session = panel.session
        self.joins = []
        self._socket = None
        self._reader = None
        self._runner = None
        self._pending = {}
        self._invocations = 0
        self._stopping = False

    def __repr__(self) -> str:  # noqa: D105
        return f"<{type(self).__name__} hub={self.hub!r} joins={len(self.joins)} running={self.running}>"

    @property
    def _ended(self) -> bool:
        """If :meth:`stop` was called or the session logged out, so the connection shouldn't open again."""
        # Only `logout` sets `_logged_out`. A socket whose token ran out, or is mid login again, connects again.
        return self._stopping is True or self.session._logged_out is True  # pyright: ignore[reportPrivateUsage]

    @property
    def running(self) -> bool:
        """If the socket is connected, or waiting to connect again."""
        return self._runner is not None and not self._runner.done()

    @property
    def url(self) -> str:
        """The hub's WebSocket address, ``wss://`` for a panel on HTTPS."""
        scheme: str = "wss" if self.session.url.startswith("https://") else "ws"
        return f"{scheme}{self.session.url[self.session.url.index('://') :]}/hubs/{self.hub}"

    async def invoke(self, target: str, arguments: list[Any]) -> Any:
        """Call a hub method and wait for its completion.

        |coro|

        Parameters
        ----------
        target : :class:`str`
            The method, eg. ``"JoinShard"``.
        arguments : list[Any]
            The method's arguments.

        Returns
        -------
        Any
            The method's `result`.

        Raises
        ------
        AMPAPIHubError
            If AMP couldn't run the call, eg. a method it doesn't have.
        ConnectionError
            If the socket isn't connected.
            If the socket closes before AMP's reply.
        TimeoutError
            If no reply comes within 15 seconds.

        """
        if self._socket is None or self._socket.closed:
            msg = f"The {self.hub} hub isn't connected."
            raise ConnectionError(msg)
        self._invocations += 1
        invocation_id: str = str(self._invocations)
        reply: asyncio.Future[Any] = asyncio.get_running_loop().create_future()
        self._pending[invocation_id] = reply

        frame: dict[str, Any] = {"type": 1, "invocationId": invocation_id, "target": target, "arguments": arguments}
        await self._socket.send_str(json.dumps(frame) + RECORD_SEPARATOR)
        try:
            return await asyncio.wait_for(reply, timeout=self._invoke_timeout)
        finally:
            self._pending.pop(invocation_id, None)

    async def join(self, target: str, arguments: list[Any]) -> None:
        """Send a join now, and keep the join for each reconnect to send again.

        |coro|

        A join already kept is sent again and kept once, eg. a shard joined again after a move. A join AMP refuses isn't
        kept.

        Parameters
        ----------
        target : :class:`str`
            The join method, eg. ``"JoinShard"``.
        arguments : list[Any]
            The join's arguments, eg. ``[tenant_id, shard_id]``.

        Raises
        ------
        AMPAPIHubError
            If AMP refuses the join, eg. ``"hubs.error.shardForbidden"`` for a shard the logged in user can't view.

        """
        if (target, arguments) not in self.joins:
            self.joins.append((target, arguments))
        result: Any = await self.invoke(target=target, arguments=arguments)
        if isinstance(result, dict) and result.get("error") is not None:  # pyright: ignore[reportUnknownMemberType]
            # A leave that ran meanwhile can have taken the join off already
            if (target, arguments) in self.joins:
                self.joins.remove((target, arguments))
            raise AMPAPIHubError(hub=self.hub, target=target, error=result.get("error"))  # pyright: ignore[reportUnknownMemberType]

    async def leave(self, join_target: str, leave_target: str, arguments: list[Any]) -> None:
        """Forget a join and send its leave, eg. ``"JoinShard"`` and ``"LeaveShard"``.

        |coro|

        A leave that fails doesn't raise. The socket has forgotten the join already, and the next connect doesn't send
        the join again.

        Parameters
        ----------
        join_target : :class:`str`
            The join method the join was sent with, eg. ``"JoinShard"``.
        leave_target : :class:`str`
            The leave method, eg. ``"LeaveShard"``.
        arguments : list[Any]
            The arguments the join was sent with.

        """
        if (join_target, arguments) in self.joins:
            self.joins.remove((join_target, arguments))

        with contextlib.suppress(AMPAPIHubError, ConnectionError, TimeoutError):
            await self.invoke(target=leave_target, arguments=arguments)

    async def start(self) -> None:
        """Connect, send each join, and keep the connection up in the background until :meth:`stop` or a logout.

        |coro|

        Raises
        ------
        AMPAPIHubError
            If AMP refuses the handshake.
        AMPAPIRequestError
            If AMP refuses the hub token.
        aiohttp.ClientError
            If the WebSocket doesn't open.

        """
        self._stopping = False
        await self._connect()
        self._runner = asyncio.create_task(self._reconnect_loop(), name=f"ampapi hub {self.hub}")

    async def stop(self) -> None:
        """Close the connection, saying goodbye to the hub first.

        |coro|

        """
        self._stopping = True
        if self._socket is not None and not self._socket.closed:
            with contextlib.suppress(ClientError, ConnectionError):
                await self._socket.send_str(json.dumps({"type": 7}) + RECORD_SEPARATOR)

            await self._socket.close()

        for task in (self._runner, self._reader):
            if task is not None and not task.done():
                task.cancel()

        await asyncio.gather(*(task for task in (self._runner, self._reader) if task is not None), return_exceptions=True)

    async def _connect(self) -> None:
        """Open the socket with a fresh hub token, do the handshake, start reading and send each join.

        A failure once the socket is open closes the socket and stops its reader. Otherwise the old reader would hand on each
        event alongside the next connect's reader.
        """
        logouts: int = self.session._logouts  # pyright: ignore[reportPrivateUsage]
        token: str = (await self.session.get_hub_token())["token"]
        # A logout while we fetched the token means the token came from a login made after it, and we stop instead
        if self.session._logouts != logouts:  # pyright: ignore[reportPrivateUsage]
            msg = f"The session logged out while the {self.hub} hub connected."
            raise _LoggedOutError(msg)

        # `get_hub_token` has just made sure the aiohttp session exists.
        client = self.session._session  # pyright: ignore[reportPrivateUsage]
        if client is None:
            msg = "The session has no aiohttp session to open a hub on."
            raise ConnectionError(msg)

        LOGGER.debug("<%s.%s> | Connecting | Hub: %s | Joins: %s", __class__.__name__, "_connect", self.hub, len(self.joins))
        self._socket = await client.ws_connect(self.url, params={"access_token": token}, heartbeat=None)
        try:
            await self._socket.send_str(json.dumps({"protocol": "json", "version": 1}) + RECORD_SEPARATOR)
            handshake = await self._socket.receive(timeout=self._silence_limit)
            if handshake.type is not WSMsgType.TEXT:
                msg = f"The {self.hub} hub closed before its handshake reply."
                raise ConnectionError(msg)  # noqa: TRY301 # The `except` below closes the socket, then raises it on

            # The reply is `{}`, or `{error}` when AMP refuses the protocol. Other frames can follow it in the message.
            frames: list[str] = [part for part in str(handshake.data).split(RECORD_SEPARATOR) if part]
            first: Any = json.loads(frames[0]) if frames else {}
            if isinstance(first, dict) and first.get("error"):  # pyright: ignore[reportUnknownMemberType]
                raise AMPAPIHubError(hub=self.hub, target="handshake", error=first.get("error"))  # noqa: TRY301 # pyright: ignore[reportUnknownMemberType]

            self._reader = asyncio.create_task(self._read(socket=self._socket), name=f"ampapi hub reader {self.hub}")
            for part in frames[1:]:
                self._handle(frame=json.loads(part))

            for target, arguments in list(self.joins):
                await self._join_again_on_connect(target=target, arguments=arguments)

            await self._on_connect()
        except BaseException:
            if self._reader is not None and not self._reader.done():
                self._reader.cancel()
            await self._socket.close()
            raise

        LOGGER.info("<%s.%s> | Connected | Hub: %s | Joins: %s", __class__.__name__, "_connect", self.hub, len(self.joins))

    async def _join_again_on_connect(self, target: str, arguments: list[Any]) -> None:
        """Send a kept join again on a new connect. A join AMP refuses now is dropped, and the panel is told."""
        result: Any = await self.invoke(target=target, arguments=arguments)
        # eg. a shard deleted since it was joined. The other joins on this socket carry on without it.
        if isinstance(result, dict) and result.get("error") is not None:  # pyright: ignore[reportUnknownMemberType]
            LOGGER.warning(
                "<%s.%s> | AMP refused a join, so we dropped it | Hub: %s | Target: %s | Arguments: %s | Error: %s",
                __class__.__name__,
                "_join_again_on_connect",
                self.hub,
                target,
                arguments,
                result.get("error"),  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]
            )
            # A leave that ran meanwhile can have taken the join off already
            if (target, arguments) in self.joins:
                self.joins.remove((target, arguments))
            error: AMPAPIHubError = AMPAPIHubError(hub=self.hub, target=target, error=result.get("error"))  # pyright: ignore[reportUnknownMemberType]
            self.panel._join_refused(target=target, arguments=arguments, error=error)  # pyright: ignore[reportPrivateUsage]

    async def _on_connect(self) -> None:
        """Run once each connect has sent its joins. A subclass overrides it, eg. :class:`TasksSocket`."""

    async def _reconnect_loop(self) -> None:
        """Connect again each time the socket drops, until :meth:`stop`, a logout, or a refusal a retry can't fix.

        `_read` returns when the socket drops, and this loop waits on it. Each try waits its delay from
        `_reconnect_delays` first, and a try that connects starts the delays over. When the loop ends for any reason
        but :meth:`stop`, the panel ends the streams and `wait_for` calls that need this socket.
        """
        attempt: int = 0
        while self._stopping is False:
            if self._reader is not None:
                await asyncio.gather(self._reader, return_exceptions=True)

            delay: int = self._reconnect_delays[min(attempt, len(self._reconnect_delays) - 1)]
            LOGGER.info("<%s.%s> | Connecting again in %s seconds | Hub: %s", __class__.__name__, "_reconnect_loop", delay, self.hub)
            await asyncio.sleep(delay=delay)
            # `stop` ends the loop quietly. A logout closes the session's hub sockets, and we don't log in again for it.
            if self._ended is True:
                if self.session._logged_out is True:  # pyright: ignore[reportPrivateUsage]
                    LOGGER.info(
                        "<%s.%s> | Hub closed, the session is logged out | Hub: %s",
                        __class__.__name__,
                        "_reconnect_loop",
                        self.hub,
                    )
                    self.panel._hub_ended(hub=self.hub, error=None)  # pyright: ignore[reportPrivateUsage]
                break

            attempt += 1
            try:
                await self._connect()
            except _LoggedOutError:
                LOGGER.info(
                    "<%s.%s> | Hub closed, the session logged out meanwhile | Hub: %s",
                    __class__.__name__,
                    "_reconnect_loop",
                    self.hub,
                )
                self.panel._hub_ended(hub=self.hub, error=None)  # pyright: ignore[reportPrivateUsage]
                break
            except (AMPAPIHubError, *LOGIN_REFUSALS) as error:
                # AMP refused the handshake, a join method, or the login the hub token needs. A retry won't change that.
                LOGGER.error(
                    "<%s.%s> | Hub closed, AMP refused it | Hub: %s | Error: %s",
                    __class__.__name__,
                    "_reconnect_loop",
                    self.hub,
                    error,
                )
                self.panel._hub_ended(hub=self.hub, error=error)  # pyright: ignore[reportPrivateUsage]
                break
            except AMPAPIRequestError as error:
                # A 401 for the hub token means a revoked or expired access token. A retry gets the same 401.
                if error.status != 401:
                    LOGGER.warning(
                        "<%s.%s> | Failed to connect again after %s seconds | Hub: %s | Error: %r",
                        __class__.__name__,
                        "_reconnect_loop",
                        delay,
                        self.hub,
                        error,
                    )
                    self._reader = None
                    continue

                LOGGER.error(
                    "<%s.%s> | Hub closed, AMP refused the session | Hub: %s | Error: %s",
                    __class__.__name__,
                    "_reconnect_loop",
                    self.hub,
                    error,
                )
                self.panel._hub_ended(hub=self.hub, error=error)  # pyright: ignore[reportPrivateUsage]
                break
            except Exception as error:  # noqa: BLE001 # We log any other error and try again after the next delay, as the error may pass
                LOGGER.warning(
                    "<%s.%s> | Failed to connect again after %s seconds | Hub: %s | Error: %r",
                    __class__.__name__,
                    "_reconnect_loop",
                    delay,
                    self.hub,
                    error,
                )
                self._reader = None
                continue

            attempt = 0
            # The joins sent again are the ones kept before the drop. A `_sync` then leaves the joins no subscription wants now.
            self.panel._in_background(coroutine=self.panel._sync())  # pyright: ignore[reportPrivateUsage]

    async def _read(self, socket: ClientWebSocketResponse) -> None:
        """Read frames until the socket closes, AMP says goodbye, or nothing arrives for 45 seconds."""
        try:
            while True:
                message = await socket.receive(timeout=self._silence_limit)
                if message.type is not WSMsgType.TEXT:
                    LOGGER.info("<%s.%s> | Socket closed | Hub: %s | Type: %s", __class__.__name__, "_read", self.hub, message.type)
                    return
                for part in str(message.data).split(RECORD_SEPARATOR):
                    if part and self._handle(frame=json.loads(part)) is False:
                        return
        except TimeoutError:
            LOGGER.warning("<%s.%s> | No frame for %s seconds | Hub: %s", __class__.__name__, "_read", self._silence_limit, self.hub)
        finally:
            for reply in self._pending.values():
                if not reply.done():
                    reply.set_exception(ConnectionError(f"The {self.hub} hub closed."))

            if not socket.closed:
                await socket.close()

    def _handle(self, frame: dict[str, Any]) -> bool:
        """Act on one frame, and return `False` when AMP closed the connection (type 7). A ping (type 6) is ignored."""
        kind: Any = frame.get("type")
        if kind == 1:
            try:
                self._on_event(target=frame.get("target", ""), arguments=frame.get("arguments", []))
            except Exception:
                LOGGER.exception("<%s.%s> | Failed to dispatch an event | Hub: %s", __class__.__name__, "_handle", self.hub)

        elif kind == 3:
            reply: Optional[asyncio.Future[Any]] = self._pending.get(str(frame.get("invocationId")))
            if reply is not None and not reply.done():
                if frame.get("error"):
                    reply.set_exception(AMPAPIHubError(hub=self.hub, target="invocation", error=frame.get("error")))
                else:
                    reply.set_result(frame.get("result"))

        elif kind == 7:
            LOGGER.info("<%s.%s> | AMP closed the hub | Hub: %s | Error: %s", __class__.__name__, "_handle", self.hub, frame.get("error"))
            return False
        return True

    def _on_event(self, target: str, arguments: list[Any]) -> None:
        """Turn one event frame into its object and hand it to the panel. Each subclass overrides it for its hub.

        The method must not block, as it runs in the read loop.
        """
        raise NotImplementedError


class ShardSocket(HubConnection):
    """The panel's socket to AMP's ``/hubs/shard`` hub, for the shard events.

    The :class:`Panel` makes and runs this socket, see :class:`Hub`.

    - The socket holds a `JoinShard` join for each shard whose events a listener, stream or `wait_for` needs.
    - The socket turns each shard event into the event's object, eg. a :class:`ShardStatus` for a ``"state"`` event.
    - The socket sends a moved shard's `JoinShard` again once the shard's move ends, as AMP drops the joins of a moved
      shard.

    .. versionadded:: 6.0.0
    """

    hub = "shard"

    async def _join_again(self, shard_id: str) -> None:
        """Send `JoinShard` again for `shard_id`, with the arguments it was joined with, if this socket holds the join."""
        for target, arguments in [entry for entry in self.joins if entry[0] == "JoinShard" and entry[1][1] == shard_id]:
            try:
                await self.join(target=target, arguments=arguments)
            except (AMPAPIHubError, ConnectionError, TimeoutError) as error:
                LOGGER.warning(
                    "<%s.%s> | Failed to join a moved shard again | Shard ID: %s | Error: %s",
                    __class__.__name__,
                    "_join_again",
                    shard_id,
                    error,
                )

    def _on_event(self, target: str, arguments: list[Any]) -> None:
        """Make a shard event's object and hand it to the panel, by the shard ID it names."""
        known: Optional[tuple[str, int, type[AMPObject[Any]], Optional[int]]] = SHARD_TARGETS.get(target)
        if known is None or len(arguments) <= known[1]:
            return
        event, index, kind, shard_index = known
        value: Any = arguments[index]
        shard_id: Any = arguments[shard_index] if shard_index is not None else value.get("shardId")
        if not isinstance(shard_id, str):
            return

        # `UserRoster` sends a list of players. The other events send a single object.
        entries: list[Any] = value if isinstance(value, list) else [value]  # pyright: ignore[reportUnknownVariableType]
        # Each console line and player takes the shard ID from the first argument, as AMP leaves the shard ID out.
        if kind is ConsoleLine or kind is ShardPlayer:
            entries = [{**entry, "shardId": shard_id} for entry in entries]
        objects: list[AMPObject[Any]] = [kind(data=entry) for entry in entries]
        data: Any = objects if isinstance(value, list) else objects[0]

        if isinstance(data, ShardStatus):
            self.panel._shard_state(state=data)  # pyright: ignore[reportPrivateUsage]
            return
        self.panel._shard_event(event=event, shard_id=shard_id, data=data)  # pyright: ignore[reportPrivateUsage]

        # We join a moved shard again once its move ends, because AMP drops the shard's joins without a word (U29a).
        if isinstance(data, ShardMigration) and data.status in MOVE_ENDED:
            LOGGER.info("<%s.%s> | A shard's move ended, so we join it again | Shard ID: %s", __class__.__name__, "_on_event", shard_id)
            self.panel._in_background(coroutine=self.panel._rejoin_moved_shard(shard_id=shard_id))  # pyright: ignore[reportPrivateUsage]
            # The shard's `data` names its old spire until it's read again
            self.panel._in_background(coroutine=self.panel._refresh_shard(shard_id=shard_id))  # pyright: ignore[reportPrivateUsage]


class SpireSocket(HubConnection):
    """The panel's socket to AMP's ``/hubs/spire`` hub, for ``"spire_state"``, ``"spire_presence"`` and ``"network_status"``.

    The :class:`Panel` makes and runs this socket, see :class:`Hub`.

    - The socket holds a `JoinSpire` join for each spire whose ``"spire_state"`` events a listener, stream or `wait_for`
      needs.
    - The socket holds a `JoinNetwork` join while a listener, stream or `wait_for` needs ``"network_status"``.
    - ``"spire_presence"`` events reach the socket without a join.

    .. versionadded:: 6.0.0
    """

    hub = "spire"

    def _on_event(self, target: str, arguments: list[Any]) -> None:
        """Hand a :class:`SpireStatus` or :class:`SpirePresence` to the panel, keyed on the spire ID the event carries.

        A network change goes to the panel's listeners.
        """
        if target == "SpireState" and arguments:
            self.panel._spire_state(state=SpireStatus(data=arguments[0]))  # pyright: ignore[reportPrivateUsage]

        elif target == "SpirePresence" and arguments:
            self.panel._spire_presence(presence=SpirePresence(data=arguments[0]))  # pyright: ignore[reportPrivateUsage]

        # `NetworkStatus` is sent as two arguments, `(kind, json)`, the second a JSON string with PascalCase keys.
        elif target == "NetworkStatus" and len(arguments) >= 2:
            status: Any = json.loads(arguments[1]) if isinstance(arguments[1], str) else {}
            fields: dict[str, Any] = status if isinstance(status, dict) else {}  # pyright: ignore[reportUnknownVariableType]
            self.panel._emit(event="network_status", data=NetworkStatus(data={"kind": arguments[0], **fields}))  # pyright: ignore[reportPrivateUsage]


class TasksSocket(HubConnection):
    """The panel's socket to AMP's ``/hubs/tasks`` hub, for ``"task"``.

    The :class:`Panel` makes and runs this socket, see :class:`Hub`.

    - AMP sends only the tasks the logged in user started.
    - The socket takes no joins.
    - On each connect, the socket hands the tasks running at that moment to the ``"task"`` listeners.

    .. versionadded:: 6.0.0
    """

    hub = "tasks"

    async def _on_connect(self) -> None:
        """Hand the logged in user's running tasks to the `task` listeners, as AMP sent no event for those before this connect."""
        try:
            tasks: list[RunningTask] = await self.panel.get_running_tasks()
        except Exception as error:  # noqa: BLE001 # A failure is logged and the socket stays up, as the seeding is only a courtesy
            LOGGER.warning("<%s.%s> | Failed to get the running tasks | Error: %r", __class__.__name__, "_on_connect", error)
            return

        for task in tasks:
            self.panel._task(task=task, seeded=True)  # pyright: ignore[reportPrivateUsage]

    def _on_event(self, target: str, arguments: list[Any]) -> None:
        """Hand a task to the panel."""
        if target == "TaskUpsert" and arguments:
            self.panel._task(task=RunningTask(data=arguments[0]))  # pyright: ignore[reportPrivateUsage]


class _Subscription:
    """One listener, stream or `wait_for`: the object it's attached to, the event it wants, and where each event goes.

    The panel joins what the subscriptions on it and on its shards and spires need, see :meth:`Panel._sync`.
    """

    owner: Hub
    event: str

    def __init__(self, owner: Hub, event: str) -> None:
        self.owner = owner
        self.event = event

    def _put(self, data: Any) -> None:
        """Take one event's data. Each subclass overrides it."""
        raise NotImplementedError

    def _close(self) -> None:
        """Let go of anything waiting on this subscription, once the panel has dropped it. Each subclass overrides it."""

    def _end(self, error: Optional[Exception]) -> bool:  # noqa: ARG002 # A subclass that reports `error` overrides it
        """End this subscription because its socket or its join ended for good, with `error` when AMP refused something.

        Returns `True` when the subscription ended and the panel drops the subscription. :class:`_Listener` overrides
        `_end` to return `False`, as a listener stays.
        """
        self._close()
        return True


class _Worker:
    """One listener's queue and the task that works through the queue in order. A slow handler holds up no other listener."""

    handler: Callable[[Any], Awaitable[None]]
    event: str
    # The events waiting for the handler, oldest first.
    items: deque[Any]
    # Set when an event is queued, to wake `_work` on an empty queue.
    ready: asyncio.Event
    task: asyncio.Task[None]

    # `metrics` comes every 3 seconds per shard, so past this many samples of one shard we drop that shard's oldest.
    # Counted per shard like `HubStream`, so a busy shard can't push out another shard's samples
    metrics_backlog: ClassVar[int] = 8

    def __init__(self, handler: Callable[[Any], Awaitable[None]], event: str) -> None:
        self.handler = handler
        self.event = event
        self.items = deque()
        self.ready = asyncio.Event()
        self.task = asyncio.create_task(self._work(), name=f"ampapi listener {event}")

    def put(self, data: Any) -> None:
        """Queue one event's data, dropping the shard's oldest sample when its `metrics` backlog is full."""
        if self.event == "metrics":
            waiting: list[Any] = [item for item in self.items if item.shard_id == data.shard_id]
            if len(waiting) >= self.metrics_backlog:
                self.items.remove(waiting[0])
        self.items.append(data)
        self.ready.set()

    async def _work(self) -> None:
        """Call the handler for each queued event's data, in order. A handler that raises is logged and skipped."""
        while True:
            if not self.items:
                self.ready.clear()
                await self.ready.wait()
                continue

            data: Any = self.items.popleft()
            try:
                await self.handler(data)
            except Exception:
                LOGGER.exception(
                    "<%s.%s> | A listener raised | Event: %s | Handler: %s",
                    __class__.__name__,
                    "_work",
                    self.event,
                    self.handler,
                )


class _Listener(_Subscription):
    """A listener from `add_listener`: its handler gets `(owner, data)` for each event, through its own worker."""

    handler: Callable[[Any, Any], Awaitable[None]]
    # The worker is made on the first event, which puts the worker on the running event loop.
    _worker: Optional[_Worker]

    def __init__(self, owner: Hub, event: str, handler: Callable[[Any, Any], Awaitable[None]]) -> None:
        super().__init__(owner=owner, event=event)
        self.handler = handler
        self._worker = None

    def _put(self, data: Any) -> None:
        """Queue `data` on this listener's worker."""
        if self._worker is None or self._worker.task.done():
            self._worker = _Worker(handler=functools.partial(self.handler, self.owner), event=self.event)
        self._worker.put(data=data)

    def _close(self) -> None:
        """Stop the worker. Events left in the queue are dropped."""
        if self._worker is not None:
            self._worker.task.cancel()

    def _end(self, error: Optional[Exception]) -> bool:  # noqa: ARG002 # A listener stays, whatever ended its socket
        """Keep the listener: it hears events again once its socket opens again."""
        return False


class _Waiter(_Subscription):
    """A `wait_for`: the first event with one of `statuses` that passes `check` settles `future`."""

    check: Optional[Callable[[Any], bool]]
    statuses: Optional[tuple[int, ...]]
    future: asyncio.Future[Any]

    def __init__(
        self,
        owner: Hub,
        event: str,
        check: Optional[Callable[[Any], bool]],
        statuses: Optional[tuple[int, ...]] = None,
    ) -> None:
        super().__init__(owner=owner, event=event)
        self.check = check
        self.statuses = statuses
        self.future = asyncio.get_running_loop().create_future()

    def _put(self, data: Any) -> None:
        """Settle `future` with `data` if its status is in `statuses` and `check` passes it.

        A `check` that raises settles `future` with its error.
        """
        if self.future.done():
            return

        if self.statuses is not None and getattr(data, STATUS_FIELDS[self.event]) not in self.statuses:
            return

        try:
            passed: bool = self.check is None or self.check(data)
        except Exception as error:  # noqa: BLE001 # The caller's `check` can raise anything, and `wait_for` raises it on
            self.future.set_exception(error)
            return

        if passed is True:
            self.future.set_result(data)

    def _close(self) -> None:
        """End a `wait_for` that hasn't finished, as the panel stopped listening."""
        self._fail(error=ConnectionError("The panel stopped listening."))

    def _end(self, error: Optional[Exception]) -> bool:
        """End a `wait_for` that hasn't finished, as the hub socket or the join it needs ended for good."""
        self._fail(error=error if error is not None else ConnectionError("The session logged out."))
        return True

    def _fail(self, error: Exception) -> None:
        """Settle `future` with `error`, unless it's settled already."""
        if not self.future.done():
            self.future.set_exception(error)
            # Marks the error as read. Without the mark, asyncio logs an unread error for a `wait_for` nobody awaits, eg. a
            # `wait_for` whose join AMP refused.
            # The mark doesn't stop a `wait_for` awaiting the future from raising the error.
            self.future.exception()


class HubStream[T](_Subscription):
    """An event's data as it comes, from :meth:`Hub.stream` on a :class:`Shard`, a :class:`Spire` or the :class:`Panel`.

    .. code-block:: python

        async with shard.stream("console", history=True) as lines:
            async for line in lines:
                print(line.text)

    - The panel sends the stream's joins on ``async with``, or at the first step of a loop over the stream.
    - Leaving the ``async with`` block, or :meth:`aclose`, closes the stream at once. The panel then sends the leave for
      each join no other listener, stream or `wait_for` needs.
    - :meth:`Panel.stop_listening` and a logout end the stream's loop once the stream's waiting events are read, see
      :class:`Hub`.
    - A hub socket AMP refuses for good, eg. a refused login, ends the stream's loop by raising AMP's refusal, eg.
      :exc:`AMPAPIHubError` or :exc:`AMPAPILoginError`.
    - With `history`, the stream gives what AMP already holds first, with no gap and no repeat before the live events,
      see :meth:`Hub.stream`.

    .. warning::
        - A bare ``async for`` that ends, eg. with `break`, leaves the stream open until Python finalizes the loop's
          iterator. Python may do that much later. Use ``async with`` to close the stream at once.
        - A slow reader loses the oldest waiting events past 1,000, with a logged warning. A ``"metrics"`` stream keeps
          the newest 8 samples of each shard.

    .. versionadded:: 6.0.0

    Attributes
    ----------
    owner : Union[:class:`Shard`, :class:`Spire`, :class:`Panel`]
        The :class:`Shard`, :class:`Spire` or :class:`Panel` the stream was made on.
        - The object sets the events the stream hears, see :class:`Hub`.
    event : :class:`HubEvent`
        The event the stream gives.
    history : :class:`bool`
        `True` when the stream gives what AMP already holds before the live events, see :meth:`Hub.stream`.

    """

    history: bool
    # The live events waiting to be read.
    _items: deque[Any]
    # Set when an event comes or the stream ends, to wake a reader waiting on an empty stream.
    _ready: asyncio.Event
    # What `history` fetched, given out before `_items`.
    _history_items: list[Any]
    # The newest history item per shard, spire or task. A live event no newer than its mark is a repeat.
    _marks: dict[str, Any]
    # The error the stream ends with once `_items` is read, when AMP refused its socket for good.
    _error: Optional[Exception]
    # If the waiting events are past the limit or not. The warning is logged once per overflow.
    _overflowing: bool
    _opened: bool
    _closed: bool

    # How many events wait before the oldest is dropped, and how many `metrics` samples per shard.
    _backlog: ClassVar[int] = 1000
    _metrics_backlog: ClassVar[int] = 8

    def __init__(self, owner: Hub, event: str, *, history: bool = False) -> None:  # noqa: D107
        super().__init__(owner=owner, event=event)
        self.history = history
        self._items = deque()
        self._ready = asyncio.Event()
        self._history_items = []
        self._marks = {}
        self._error = None
        self._overflowing = False
        self._opened = False
        self._closed = False

    def __repr__(self) -> str:  # noqa: D105
        return f"<HubStream event={self.event!r} owner={self.owner!r} closed={self.closed}>"

    async def __aenter__(self) -> Self:  # noqa: D105
        await self._open()
        return self

    async def __aexit__(  # noqa: D105
        self,
        exc_type: Optional[type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        # A failure to leave can't hide an error from the block, as the leave runs in the background
        self._leave_soon()

    def __aiter__(self) -> AsyncIterator[T]:  # noqa: D105
        # A generator closes the stream when Python finalizes a loop that ended over the stream
        return self._iterate()

    async def __anext__(self) -> T:  # noqa: D105
        await self._open()
        return await self._next()

    @property
    def closed(self) -> bool:
        """If the stream has closed or not. A closed stream gives no more events once the waiting events are read."""
        return self._closed

    async def aclose(self) -> None:
        """Close the stream at once. A loop over the stream ends once the stream's waiting events are read.

        |coro|

        The panel sends the leave for each join no other listener, stream or `wait_for` needs.

        """
        self._leave_soon()

    def _leave_soon(self) -> None:
        """Close the stream without raising, as the leave runs in the background."""
        if self._closed is True:
            return
        if self._opened is True:
            self.owner._hub_panel()._unsubscribe_soon(subscription=self)  # pyright: ignore[reportPrivateUsage]
        self._close()

    def _put(self, data: Any) -> None:
        """Queue one live event, dropping the oldest past the backlog, and per shard for `metrics`."""
        if self._closed is True:
            return
        if self.event == "metrics":
            waiting: list[Any] = [item for item in self._items if item.shard_id == data.shard_id]
            if len(waiting) >= self._metrics_backlog:
                self._items.remove(waiting[0])
        elif len(self._items) >= self._backlog:
            self._items.popleft()
            if self._overflowing is False:
                self._overflowing = True
                LOGGER.warning(
                    "<%s.%s> | A stream's reader fell behind, so its oldest events are dropped | Event: %s | Owner: %s",
                    __class__.__name__,
                    "_put",
                    self.event,
                    self.owner,
                )
        self._items.append(data)
        self._ready.set()

    def _close(self) -> None:
        """Mark the stream closed and wake a reader waiting on it."""
        self._closed = True
        self._ready.set()

    def _end(self, error: Optional[Exception]) -> bool:
        """Close the stream because its socket or its join ended for good.

        The loop over the stream raises `error` once the waiting events are read, or just ends with no `error`.
        """
        self._error = error
        self._close()
        return True

    async def _open(self) -> None:
        """Subscribe on the first use, then fetch the history when asked. A failure closes the stream and raises."""
        if self._opened is True:
            return
        self._opened = True
        panel: Panel = self.owner._hub_panel()  # pyright: ignore[reportPrivateUsage]
        await panel._subscribe(subscription=self)  # pyright: ignore[reportPrivateUsage]
        if self.history is False:
            return

        try:
            self._history_items = await panel._history(owner=self.owner, event=self.event)  # pyright: ignore[reportPrivateUsage]
        except BaseException:
            self._leave_soon()
            raise

        for item in self._history_items:
            key, order = self._order(item=item)
            if key not in self._marks or order > self._marks[key]:
                self._marks[key] = order

    async def _next(self) -> T:
        """The next history item, then the next live event that isn't a repeat of the history."""
        if self._history_items:
            return self._history_items.pop(0)

        while True:
            while not self._items:
                if self._closed is True:
                    if self._error is not None:
                        raise self._error
                    raise StopAsyncIteration
                self._ready.clear()
                await self._ready.wait()

            item: Any = self._items.popleft()
            if len(self._items) < self._backlog:
                self._overflowing = False
            if self._repeats(item=item) is False:
                return item

    async def _iterate(self) -> AsyncIterator[T]:
        """Give each event until the stream closes, then close the stream however the loop ended."""
        try:
            while True:
                try:
                    item: T = await self.__anext__()
                except StopAsyncIteration:
                    return
                yield item
        finally:
            self._leave_soon()

    def _order(self, item: Any) -> tuple[str, Any]:
        """What a history item or a live event is keyed by, and how new it is, for the event this stream gives."""
        if self.event == "console":
            return item.shard_id, item.seq
        if self.event == "state":
            return item.shard_id, item.revision
        if self.event == "spire_state":
            return item.spire_id, datetime.fromisoformat(item.last_heartbeat)
        return item.id, datetime.fromisoformat(item.updated_at)

    def _repeats(self, item: Any) -> bool:
        """If a live event is no newer than the history gave for its shard, spire or task."""
        if not self._marks:
            return False
        key, order = self._order(item=item)
        return key in self._marks and order <= self._marks[key]


class Hub:
    """Live events from AMP: a shard's console and state, players joining and leaving, running tasks, and more.

    :class:`Panel`, :class:`Spire` and :class:`Shard` share these methods. The object a method is called on picks the
    shards and spires the events come from.

    .. code-block:: python

        # Print each console line from one shard
        async def on_console(shard: Shard, line: ConsoleLine) -> None:
            print(shard.display_name, line.text)


        shard.add_listener(on_console, "console")

        # Wait for the shard to stop, eg. from the web panel
        state: ShardStatus = await shard.wait_for("state", status=ShardState.stopped, timeout=600)

        # Read the panel's tasks as they update
        async with panel.stream("task", history=True) as tasks:
            async for task in tasks:
                print(task.name, task.progress_percent)

    Three ways to get events:

    - :meth:`add_listener`, or the :meth:`listen` decorator: calls a coroutine function with each event until
      :meth:`remove_listener`. Suits a bot or a dashboard that runs all the time.
    - :meth:`stream`: hands the events to an ``async for`` loop while the loop runs.
    - :meth:`wait_for`: waits for a single event, eg. a shard stopping. For the end of a start, stop or restart you
      make, use the call's own `wait` instead, eg. ``await shard.start(wait=True)``.

    :meth:`Panel.stop_listening` removes all three kinds at once.

    What each object hears:

    - A :class:`Shard`: the shard's own events and tasks.
    - A :class:`Spire`: the spire's own events and tasks, and the events of each shard on the spire. A shard moved onto
      the spire is heard from then on, and a shard moved away is no longer heard.
    - The :class:`Panel`: the events of all shards and spires the logged in user can view, all the tasks the logged in
      user started, and ``"network_status"``.

    ====================================== ============================ ===================
    Event                                  Data                         Heard on
    ====================================== ============================ ===================
    ``"console"``                          :class:`ConsoleLine`         Shard, Spire, Panel
    ``"state"``                            :class:`ShardStatus`         Shard, Spire, Panel
    ``"lifecycle"``                        :class:`LifecycleEvent`      Shard, Spire, Panel
    ``"metrics"``                          :class:`ShardMetrics`        Shard, Spire, Panel
    ``"players"``                          list[:class:`ShardPlayer`]   Shard, Spire, Panel
    ``"player_joined"``, ``"player_left"`` :class:`ShardPlayer`         Shard, Spire, Panel
    ``"migration"``                        :class:`ShardMigration`      Shard, Spire, Panel
    ``"snapshot"``                         :class:`ShardSnapshots`      Shard, Spire, Panel
    ``"schedule_run"``                     :class:`ScheduleExecution`   Shard, Spire, Panel
    ``"task"``                             :class:`RunningTask`         Shard, Spire, Panel
    ``"spire_state"``                      :class:`SpireStatus`         Spire, Panel
    ``"spire_presence"``                   :class:`SpirePresence`       Spire, Panel
    ``"network_status"``                   :class:`NetworkStatus`       Panel
    ====================================== ============================ ===================

    ``"task"`` events carry only the tasks the logged in user started.

    .. warning::
        - An event that happens before its listener or stream is added is missed. Add it before the call that causes
          the events, eg. before :meth:`Shard.start`, as AMP sends the first events within milliseconds.
        - Console lines sent while the connection to AMP drops and reconnects are lost. To read the missed lines, call
          :meth:`Shard.get_console_history`, or open a ``"console"`` stream with ``history=True``.

    .. note::
        After a logout:

        - Listeners stay, and resume after the next login.
        - A stream's loop ends once the waiting events are read.
        - A :meth:`wait_for` still waiting raises :exc:`ConnectionError`.

    .. note::
        Use the shard and spire objects the panel hands out, eg. from :meth:`Panel.get_shard`. Only the panel's object
        for a shard or spire hears that shard's or spire's events. These methods raise :exc:`ValueError` on another
        copy.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    session : Union[:class:`Session`, :class:`TokenSession`]
        The session the panel's hub sockets get their hub tokens through.

    Attributes
    ----------
    session : Union[:class:`Session`, :class:`TokenSession`]
        The session the panel's hub sockets get their hub tokens through.

    """

    session: Union[Session, TokenSession]
    # Which objects' column of `EVENTS` this class is.
    _level: ClassVar[Level]
    # The listeners, streams and `wait_for` calls attached to this object.
    _subscriptions: list[_Subscription]

    def __init__(self, session: Union[Session, TokenSession]) -> None:  # noqa: D107
        self.session = session
        self._subscriptions = []

    @overload
    def add_listener(self, handler: Callable[[Any, ConsoleLine], Awaitable[None]], name: Literal["console"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, ShardStatus], Awaitable[None]], name: Literal["state"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, LifecycleEvent], Awaitable[None]], name: Literal["lifecycle"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, ShardMetrics], Awaitable[None]], name: Literal["metrics"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, list[ShardPlayer]], Awaitable[None]], name: Literal["players"]) -> None: ...
    @overload
    def add_listener(
        self,
        handler: Callable[[Any, ShardPlayer], Awaitable[None]],
        name: Literal["player_joined", "player_left"],
    ) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, ShardMigration], Awaitable[None]], name: Literal["migration"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, ShardSnapshots], Awaitable[None]], name: Literal["snapshot"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, ScheduleExecution], Awaitable[None]], name: Literal["schedule_run"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, SpireStatus], Awaitable[None]], name: Literal["spire_state"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, SpirePresence], Awaitable[None]], name: Literal["spire_presence"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, NetworkStatus], Awaitable[None]], name: Literal["network_status"]) -> None: ...
    @overload
    def add_listener(self, handler: Callable[[Any, RunningTask], Awaitable[None]], name: Literal["task"]) -> None: ...
    def add_listener(self, handler: Callable[[Any, Any], Awaitable[None]], name: HubEvent) -> None:
        """Call a coroutine function with each of this object's events of one kind, as ``(obj, data)``.

        The listener is registered at once. The panel opens the hub socket and sends the listener's joins in the
        background, see :class:`Hub`.

        - Each listener has a separate queue, which keeps the listener's events in order.
        - A slow handler holds up no other listener.
        - A slow ``"metrics"`` listener keeps only the newest 8 waiting samples of each shard the listener hears.
        - A ``"task"`` listener also gets the tasks running at the moment the tasks socket connects, each time the socket
          connects.

        .. warning::
            - A handler that raises is logged, and the listener goes on with the next event.
            - A join AMP refuses is logged as a warning, naming the shard or spire and AMP's reason, eg.
              ``"hubs.error.shardForbidden"`` for a shard the logged in user can't view. The listener stays added, and
              hears no event that needs the refused join.

        Parameters
        ----------
        handler : Callable[[Any, Any], Awaitable[None]]
            The coroutine function. It gets this object first, then the event's data.
            - A bound method works too, eg. a discord.py cog's `self.on_console`.
        name : :class:`HubEvent`
            The event, eg. ``"console"``.

        Raises
        ------
        TypeError
            If this object doesn't hear the event, eg. ``"network_status"`` on a :class:`Shard`.
        ValueError
            If the panel holds another object for this shard or spire ID. Use the panel's object, eg. from
            :meth:`Panel.get_shard`.
        RuntimeError
            If no event loop is running, eg. before `asyncio.run`. Add the listener from inside a coroutine.

        """
        self._check_subscription(name=name)
        self._hub_panel()._subscribe_soon(subscription=_Listener(owner=self, event=name, handler=handler))  # pyright: ignore[reportPrivateUsage]

    @overload
    def listen[F: Callable[[Any, ConsoleLine], Awaitable[None]]](self, name: Literal["console"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ShardStatus], Awaitable[None]]](self, name: Literal["state"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, LifecycleEvent], Awaitable[None]]](self, name: Literal["lifecycle"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ShardMetrics], Awaitable[None]]](self, name: Literal["metrics"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, list[ShardPlayer]], Awaitable[None]]](self, name: Literal["players"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ShardPlayer], Awaitable[None]]](
        self,
        name: Literal["player_joined", "player_left"],
    ) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ShardMigration], Awaitable[None]]](self, name: Literal["migration"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ShardSnapshots], Awaitable[None]]](self, name: Literal["snapshot"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, ScheduleExecution], Awaitable[None]]](self, name: Literal["schedule_run"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, SpireStatus], Awaitable[None]]](self, name: Literal["spire_state"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, SpirePresence], Awaitable[None]]](self, name: Literal["spire_presence"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, NetworkStatus], Awaitable[None]]](self, name: Literal["network_status"]) -> Callable[[F], F]: ...
    @overload
    def listen[F: Callable[[Any, RunningTask], Awaitable[None]]](self, name: Literal["task"]) -> Callable[[F], F]: ...
    def listen[F: Callable[[Any, Any], Awaitable[None]]](self, name: HubEvent) -> Callable[[F], F]:
        """Add the decorated coroutine function as this object's listener, the decorator form of :meth:`add_listener`.

        .. code-block:: python

            @panel.listen("state")
            async def on_state(panel: Panel, data: ShardStatus) -> None:
                print(data.shard_id, data.status)

        Parameters
        ----------
        name : :class:`HubEvent`
            The event, eg. ``"state"``.

        Returns
        -------
        Callable
            The decorator, which hands back the function as it was.

        Raises
        ------
        TypeError
            If this object doesn't hear the event, eg. ``"network_status"`` on a :class:`Shard`.
        ValueError
            If the panel holds another object for this shard or spire ID. Use the panel's object, eg. from
            :meth:`Panel.get_shard`.
        RuntimeError
            If no event loop is running, eg. before `asyncio.run`. Add the listener from inside a coroutine.

        """

        def register(handler: F) -> F:
            self.add_listener(handler, name)
            return handler

        return register

    def remove_listener(self, handler: Callable[[Any, Any], Awaitable[None]], name: HubEvent) -> None:
        """Remove a listener that :meth:`add_listener` added.

        - The listener stops at once. Events waiting in the listener's queue are dropped.
        - In the background, the panel sends the leave for each join no other listener, stream or `wait_for` needs.

        Parameters
        ----------
        handler : Callable[[Any, Any], Awaitable[None]]
            The coroutine function that was added.
            - A function equal to the added function works too, eg. a fresh `self.on_x` for a bound method.
        name : :class:`HubEvent`
            The event the listener was added for.

        """
        # Matched with `==`: each `self.on_x` makes a new bound method, equal to the one added but never the same object.
        found: list[_Subscription] = [
            entry for entry in self._subscriptions if isinstance(entry, _Listener) and entry.event == name and entry.handler == handler
        ]
        for subscription in found:
            self._hub_panel()._unsubscribe_soon(subscription=subscription)  # pyright: ignore[reportPrivateUsage]

    @overload
    def stream(self, name: Literal["console"], *, history: bool = ...) -> HubStream[ConsoleLine]: ...
    @overload
    def stream(self, name: Literal["state"], *, history: bool = ...) -> HubStream[ShardStatus]: ...
    @overload
    def stream(self, name: Literal["lifecycle"], *, history: bool = ...) -> HubStream[LifecycleEvent]: ...
    @overload
    def stream(self, name: Literal["metrics"], *, history: bool = ...) -> HubStream[ShardMetrics]: ...
    @overload
    def stream(self, name: Literal["players"], *, history: bool = ...) -> HubStream[list[ShardPlayer]]: ...
    @overload
    def stream(self, name: Literal["player_joined", "player_left"], *, history: bool = ...) -> HubStream[ShardPlayer]: ...
    @overload
    def stream(self, name: Literal["migration"], *, history: bool = ...) -> HubStream[ShardMigration]: ...
    @overload
    def stream(self, name: Literal["snapshot"], *, history: bool = ...) -> HubStream[ShardSnapshots]: ...
    @overload
    def stream(self, name: Literal["schedule_run"], *, history: bool = ...) -> HubStream[ScheduleExecution]: ...
    @overload
    def stream(self, name: Literal["spire_state"], *, history: bool = ...) -> HubStream[SpireStatus]: ...
    @overload
    def stream(self, name: Literal["spire_presence"], *, history: bool = ...) -> HubStream[SpirePresence]: ...
    @overload
    def stream(self, name: Literal["network_status"], *, history: bool = ...) -> HubStream[NetworkStatus]: ...
    @overload
    def stream(self, name: Literal["task"], *, history: bool = ...) -> HubStream[RunningTask]: ...
    def stream(self, name: HubEvent, *, history: bool = False) -> HubStream[Any]:
        """Make a stream of this object's events of one kind, for an ``async for`` loop, see :class:`HubStream`.

        Parameters
        ----------
        name : :class:`HubEvent`
            The event, eg. ``"console"``.
        history : :class:`bool`, optional
            `True` for the stream to give what AMP already holds before the live events, by default False.
            - ``"console"``: the console history of each shard the stream hears, oldest first.
            - ``"task"``: the running tasks aimed at this shard or spire, or the logged in user's running tasks on the panel.
            - ``"state"``: the :class:`ShardStatus` of each shard the stream hears, from :meth:`Shard.get_state`.
            - ``"spire_state"``: the :class:`SpireStatus` of each spire the stream hears, from :meth:`Spire.get_state`.
            - Other events have nothing to give first.

        Returns
        -------
        :class:`HubStream`
            The stream, which opens on ``async with`` or at the first step of a loop over the stream.
            - With `history` on a spire or the panel, a shard whose earlier events fail to load is skipped, with a warning.

        Raises
        ------
        TypeError
            If this object doesn't hear the event, eg. ``"network_status"`` on a :class:`Shard`.
        ValueError
            If the panel holds another object for this shard or spire ID. Use the panel's object, eg. from
            :meth:`Panel.get_shard`.
        AMPAPIHubError
            If AMP refuses the join for this shard or spire. The stream raises the error as the stream opens.

        """
        self._check_subscription(name=name)
        return HubStream(owner=self, event=name, history=history)

    @overload
    async def wait_for(
        self,
        name: Literal["console"],
        *,
        check: Optional[Callable[[ConsoleLine], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ConsoleLine: ...
    @overload
    async def wait_for(
        self,
        name: Literal["state"],
        *,
        status: Optional[Union[ShardState, Collection[ShardState]]] = ...,
        check: Optional[Callable[[ShardStatus], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ShardStatus: ...
    @overload
    async def wait_for(
        self,
        name: Literal["lifecycle"],
        *,
        check: Optional[Callable[[LifecycleEvent], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> LifecycleEvent: ...
    @overload
    async def wait_for(
        self,
        name: Literal["metrics"],
        *,
        check: Optional[Callable[[ShardMetrics], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ShardMetrics: ...
    @overload
    async def wait_for(
        self,
        name: Literal["players"],
        *,
        check: Optional[Callable[[list[ShardPlayer]], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> list[ShardPlayer]: ...
    @overload
    async def wait_for(
        self,
        name: Literal["player_joined", "player_left"],
        *,
        check: Optional[Callable[[ShardPlayer], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ShardPlayer: ...
    @overload
    async def wait_for(
        self,
        name: Literal["migration"],
        *,
        status: Optional[Union[MigrationStatus, Collection[MigrationStatus]]] = ...,
        check: Optional[Callable[[ShardMigration], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ShardMigration: ...
    @overload
    async def wait_for(
        self,
        name: Literal["snapshot"],
        *,
        check: Optional[Callable[[ShardSnapshots], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ShardSnapshots: ...
    @overload
    async def wait_for(
        self,
        name: Literal["schedule_run"],
        *,
        check: Optional[Callable[[ScheduleExecution], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> ScheduleExecution: ...
    @overload
    async def wait_for(
        self,
        name: Literal["spire_state"],
        *,
        check: Optional[Callable[[SpireStatus], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> SpireStatus: ...
    @overload
    async def wait_for(
        self,
        name: Literal["spire_presence"],
        *,
        check: Optional[Callable[[SpirePresence], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> SpirePresence: ...
    @overload
    async def wait_for(
        self,
        name: Literal["network_status"],
        *,
        check: Optional[Callable[[NetworkStatus], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> NetworkStatus: ...
    @overload
    async def wait_for(
        self,
        name: Literal["task"],
        *,
        status: Optional[Union[TaskState, Collection[TaskState]]] = ...,
        check: Optional[Callable[[RunningTask], bool]] = ...,
        timeout: Optional[float] = ...,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> RunningTask: ...
    async def wait_for(
        self,
        name: HubEvent,
        *,
        status: Optional[Union[int, Collection[int]]] = None,
        check: Optional[Callable[[Any], bool]] = None,
        timeout: Optional[float] = None,  # noqa: ASYNC109 # `timeout` as discord.py's `wait_for` takes it
    ) -> Any:
        """Wait for the first event of one kind from this shard, spire or panel that matches `status` and passes `check`.

        |coro|

        eg. ``await shard.wait_for("state", status=ShardState.stopped, timeout=300)``.

        .. warning::
            - A ``"state"`` `wait_for` made right after :meth:`Shard.start`, :meth:`Shard.stop` or :meth:`Shard.restart`
              can end on the status from before the start, stop or restart, as AMP sends the new status a moment
              later. Use the call's own `wait` instead, eg. ``await shard.start(wait=True)``.
            - A `wait_for` whose `status` holds only a success waits out its `timeout`, or forever without a `timeout`,
              when the shard, task or migration fails. Add the failure, eg. :attr:`ShardState.failed_startup`,
              :attr:`TaskState.failed` or :attr:`MigrationStatus.failed`, then check which status came back.

        .. note::
            A ``"state"`` `wait_for` also counts each shard's current status, read with a REST call per shard.

        Parameters
        ----------
        name : :class:`HubEvent`
            The event, eg. ``"state"``. :class:`Hub` lists the events and the data each one carries.
        status : Union[:class:`ShardState`, :class:`TaskState`, :class:`MigrationStatus`, Collection, None], optional
            The status to wait for, or a tuple or list of statuses to wait for any of them, by default None for any
            status.
            - ``"state"``: a :class:`ShardState`, matched against :attr:`ShardStatus.status`.
            - ``"task"``: a :class:`TaskState`, matched against :attr:`RunningTask.state`.
            - ``"migration"``: a :class:`MigrationStatus`, matched against :attr:`ShardMigration.status`.
            - Other events have no status. Use `check` for those.
        check : Union[Callable[[Any], :class:`bool`], None], optional
            A function given each event's data that returns `True` for the event to wait for, by default None for the
            first event.
            - With `status` given, `check` sees only the events that match `status`.
        timeout : Union[:class:`float`, None], optional
            The most seconds to wait, the time to connect to AMP included, by default None to wait as long as it takes.

        Returns
        -------
        Any
            The event's data, eg. a :class:`ShardStatus`.

        Raises
        ------
        TypeError
            If this object doesn't hear the event, eg. ``"network_status"`` on a :class:`Shard`.
        TypeError
            If `status` is given for an event other than ``"state"``, ``"task"`` or ``"migration"``.
        ValueError
            If the panel holds another object for this shard or spire ID. Use the panel's object, eg. from
            :meth:`Panel.get_shard`.
        AMPAPIHubError
            If AMP refuses this shard's or spire's events, eg. as the logged in user can't view the shard.
        TimeoutError
            If no event matches `status` and passes `check` within `timeout` seconds.
        ConnectionError
            If :meth:`Panel.stop_listening` or a logout ends the `wait_for`.

        """
        self._check_subscription(name=name)
        statuses: Optional[tuple[int, ...]] = None
        if status is not None:
            if name not in STATUS_FIELDS:
                msg = f"{name!r} events have no status to wait for. Use `check` instead."
                raise TypeError(msg)
            # One status, or any of several. The enums are all `IntEnum`, so a lone status is an `int`.
            statuses = (status,) if isinstance(status, int) else tuple(status)

        waiter: _Waiter = _Waiter(owner=self, event=name, check=check, statuses=statuses)
        panel: Panel = self._hub_panel()
        try:
            async with asyncio.timeout(timeout):
                # Read before the `wait_for` joins: only a spire socket open already holds statuses worth trusting
                holders: list[Spire] = (
                    panel._spire_status_holders(owner=self) if name == "spire_state" else []  # pyright: ignore[reportPrivateUsage]
                )
                await panel._subscribe(subscription=waiter)  # pyright: ignore[reportPrivateUsage]
                # The current status counts too, read from AMP once the `wait_for` is listening
                if name == "state":
                    await panel._read_shard_states(owner=self, waiter=waiter)  # pyright: ignore[reportPrivateUsage]
                for holder in holders:
                    if holder.state is not None:
                        waiter._put(data=holder.state)  # pyright: ignore[reportPrivateUsage]
                return await waiter.future
        finally:
            # An event already in hand comes back even if the leave fails, as the leave runs in the background
            panel._unsubscribe_soon(subscription=waiter)  # pyright: ignore[reportPrivateUsage]

    def _hub_panel(self) -> Panel:
        """The panel whose sockets this object's events come through. Each class says which."""
        raise NotImplementedError

    def _check_subscription(self, name: str) -> None:
        """Raise before anything joins when this object doesn't hear `name`, or isn't the panel's object for its ID."""
        if name not in EVENTS:
            msg = f"There is no hub event {name!r}."
            raise TypeError(msg)
        if self._level not in EVENTS[name]:
            msg = f"A {self._level} doesn't hear {name!r}."
            raise TypeError(msg)
        if self._hub_panel()._holds_another(owner=self) is True:  # pyright: ignore[reportPrivateUsage]
            msg = (
                f"The panel holds another object for this {self._level}'s ID, and only that object hears its events. "
                "Use the panel's object, eg. from `await panel.get_shard(...)`."
            )
            raise ValueError(msg)

    def _wants(self, events: frozenset[str]) -> bool:
        """If a listener, stream or `wait_for` on this object wants any of `events`."""
        return any(subscription.event in events for subscription in self._subscriptions)

    def _emit(self, event: str, data: Any, *, seeded: bool = False) -> None:
        """Hand `data` to each subscription on this object that wants `event`. Seeded tasks go to listeners only."""
        for subscription in list(self._subscriptions):
            if subscription.event == event and (seeded is False or isinstance(subscription, _Listener)):
                subscription._put(data=data)  # pyright: ignore[reportPrivateUsage]

    def _close_subscriptions(self) -> None:
        """End and drop each listener, stream and `wait_for` on this object."""
        for subscription in self._subscriptions:
            subscription._close()  # pyright: ignore[reportPrivateUsage]

        self._subscriptions.clear()
