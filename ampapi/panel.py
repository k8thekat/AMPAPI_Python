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
import logging
import time
import weakref

# from typing import TYPE_CHECKING, ClassVar, Optional, Self
from typing import TYPE_CHECKING, Any, ClassVar, Optional, Self, Union

from aiohttp import ClientError

from ._enums import CloneContent
from .accounts import AccountModule
from .analytics import AnalyticsModule
from .audit import AuditModule
from .credentials import CredentialModule
from .enrollments import EnrollmentModule
from .errors import AMPAPIHubError, AMPAPIRequestError
from .https import HTTPSModule
from .hubs import EVENT_HUBS, JOINED_SHARD_EVENTS, Hub, HubConnection, ShardSocket, SpireSocket, TasksSocket
from .licence import LicenceModule
from .networking import NetworkModule
from .objects import SpirePresence
from .platform import PlatformModule
from .shards import Shard, ShardModule
from .spires import Spire, SpireModule
from .tasks import TaskModule
from .templates import TemplateModule

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Coroutine
    from types import TracebackType

    from ._types import (
        ShardAttentionResponse,
        ShardCloneRequest,
        ShardCloneResponse,
        ShardCreatedResponse,
        ShardCreateRequest,
        ShardEndpointResponse,
        ShardResponse,
        SpireResponse,
    )
    from .hubs import _Subscription, _Waiter  # pyright: ignore[reportPrivateUsage]
    from .objects import ConsoleHistory, ConsoleLine, RunningTask, ShardStatus, SpireStatus
    from .session import Session, TokenSession

__all__ = ("Panel",)

LOGGER: logging.Logger = logging.getLogger(__name__)

# The socket class for each of AMP's hubs.
SOCKET_CLASSES: dict[str, type[HubConnection]] = {"shard": ShardSocket, "spire": SpireSocket, "tasks": TasksSocket}


class Panel(
    Hub,
    AccountModule,
    AnalyticsModule,
    AuditModule,
    CredentialModule,
    EnrollmentModule,
    HTTPSModule,
    LicenceModule,
    NetworkModule,
    PlatformModule,
    ShardModule,
    SpireModule,
    TaskModule,
    TemplateModule,
):
    """An AMP 3 panel, with every call this library wraps.

    The calls come from the `...Module` classes the panel is built from, and each call goes through the panel's
    :class:`Session` or :class:`TokenSession`. The calls over all of the panel's shards or spires are the panel's own,
    eg. :meth:`get_shards`.

    The panel keeps the shard and spire objects it hands out, one object for each ID, so
    ``panel.get_shard(shard_id=...)`` gives back the same object each time, with its `data` and `display_name` brought
    up to date.

    The panel also carries AMP's live events, on itself and on its shards and spires. :class:`Hub` says how the panel
    opens the hub sockets and sends the joins.

    .. note::
        Through a :class:`Session`, any call that needs a session logs in first when it has to, so it can raise
        :exc:`AMPAPILoginError`, :exc:`AMPAPIPasskeyRequiredError` or :exc:`AMPAPIPasswordChangeRequiredError` from that
        login. See :class:`Session`.

    .. note::
        Through a :class:`TokenSession`, a call AMP refuses from an access token raises :exc:`AMPAPITokenSessionError`.
        Each of those calls says so in a note. See :class:`TokenSession`.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    session : Union[:class:`Session`, :class:`TokenSession`]
        The session to send calls through.
        - Leaving an ``async with`` block, or calling :meth:`clean_up`, closes the session.
        - A `Session` logs out first. A `TokenSession` sends nothing, and its token keeps working.
    shard_class : type[:class:`Shard`], optional
        The class the panel makes its shards from, eg. a subclass of your own, by default :class:`Shard`.
    spire_class : type[:class:`Spire`], optional
        The class the panel makes its spires from, by default :class:`Spire`.

    """

    _level = "panel"
    shard_class: type[Shard]
    spire_class: type[Spire]
    _shards: dict[str, Shard]
    _spires: dict[str, Spire]
    # The open hub sockets, by hub: ``"shard"``, ``"spire"`` and ``"tasks"``. Each opens when it's first needed.
    _sockets: dict[str, HubConnection]
    # Held while `_sync` opens, joins, leaves or closes, to keep two changes at once from opening the same hub twice.
    _sync_lock: asyncio.Lock
    # The joins AMP refused, as `(target, ID)`. A panel- or spire-wide scope doesn't ask for these joins again.
    _refused: set[tuple[str, str]]
    # The shard IDs a `_sync` has covered or `_follow_new_shard` has looked up. A new shard is looked up once.
    _seen_shards: set[str]
    # The newest state of each shard `_follow_new_shard` is looking up, delivered once the shard is held.
    _new_shard_states: dict[str, ShardStatus]
    # The tasks a hub event or a listener change started. We hold each task until it ends, as asyncio may collect a task
    # we don't hold.
    _background: set[asyncio.Task[None]]
    # The `time.monotonic` time before which `_relist_soon` doesn't list the shards again.
    _relist_after: float

    # The fewest seconds between two re-lists for a spire scope, see `_relist_soon`.
    _relist_every: ClassVar[float] = 10.0
    # How many history calls a spire- or panel-wide stream runs at once.
    _history_parallel: ClassVar[int] = 8

    def __init__(  # noqa: D107
        self,
        session: Union[Session, TokenSession],
        *,
        shard_class: type[Shard] = Shard,
        spire_class: type[Spire] = Spire,
    ) -> None:
        super().__init__(session=session)
        self.shard_class = shard_class
        self.spire_class = spire_class
        self._shards = {}
        self._spires = {}
        self._sockets = {}
        self._sync_lock = asyncio.Lock()
        self._refused = set()
        self._seen_shards = set()
        self._new_shard_states = {}
        self._background = set()
        self._relist_after = 0.0

        # After a logout, the listeners' sockets open again at the session's next login
        self.session._login_hooks.append(weakref.WeakMethod(self._resume_after_login))  # pyright: ignore[reportPrivateUsage]

    async def __aenter__(self) -> Self:  # noqa: D105
        return self

    async def __aexit__(  # noqa: D105
        self,
        exc_type: Optional[type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        await self.clean_up()

    async def clean_up(self) -> None:
        """Stop listening, then close the session with the session's own `clean_up`.

        |coro|

        Endpoint: ``POST /api/auth/logout`` for a :class:`Session`

        - A :class:`Session` logs out, then closes, see :meth:`Session.clean_up`.
        - A :class:`TokenSession` sends nothing, and its access token keeps working.

        """
        await self.stop_listening()
        await self.session.clean_up()

    def _make_shard(self, data: ShardResponse, created: Optional[ShardCreatedResponse] = None) -> Shard:
        """The shard object we keep for `data`'s ID, brought up to date, or a new `shard_class` one we keep from now on.

        `created` only reaches a new object. A listing that raced `create_shard` could have kept the shard first, and
        that object keeps `None` for the creation reply.
        """
        shard: Optional[Shard] = self._shards.get(data["id"])
        if shard is None:
            # `created` only when there's a creation reply, so a `shard_class` written as `__init__(self, module, data)` still works
            if created is not None:
                shard = self.shard_class(module=self, data=data, created=created)
            else:
                shard = self.shard_class(module=self, data=data)
            self._shards[shard.id] = shard
        else:
            shard._update_data(data=data)  # pyright: ignore[reportPrivateUsage]
        return shard

    async def clone_shard(
        self,
        shard_id: str,
        new_name: str,
        *,
        content: CloneContent = CloneContent.both,
        target_spire_id: Optional[str] = None,
    ) -> Shard:
        """Copy a shard into a new one.

        |coro|

        Endpoints: ``POST /api/shards/{shard_id}/clone``, then ``GET /api/shards/{shard_id}`` for the copy

        A ``"ShardClone"`` task copies the files, so follow the clone with :meth:`TaskModule.get_running_tasks`. A copy
        of the configuration alone, `content` :attr:`CloneContent.configuration`, is finished when this call returns.
        The copy's ports are free ones on its spire, so they can differ from the original's.

        Parameters
        ----------
        shard_id : :class:`str`
            The shard to copy.
        new_name : :class:`str`
            The copy's display name.
        content : :class:`CloneContent`, optional
            What to copy, by default `CloneContent.both`.
        target_spire_id : Union[:class:`str`, None], optional
            The spire to put the copy on, by default None (the same one).

        Returns
        -------
        :class:`Shard`
            The copy, of the panel's `shard_class`. It is there at once, but its `installedAt` is `None` even when the
            original was installed, so run :meth:`update_shard` on it before starting it.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `content` is 0 `shards.error.cloneNothing`.\n
            **400** - If there's no spire with that ID `shards.error.spireNotFound`.\n
            **409** - If the copy takes the files while the original runs or is busy.\n
            If reading the copy back fails. The copy was still made, and a note on the error names the copy's ID for
            :meth:`get_shard`.

        """
        data: ShardCloneRequest = {"newName": new_name, "content": content, "targetSpireId": target_spire_id}
        # AMP only sends back the copy's ID, so we get the copy itself after.
        result: ShardCloneResponse = await self._request(method="POST", path=f"/api/shards/{shard_id}/clone", data=data)
        try:
            return await self.get_shard(shard_id=result["shardId"])
        except AMPAPIRequestError as error:
            error.add_note(f"The copy was made, but reading it back failed. Read it with get_shard. | Copy ID: {result['shardId']}")
            raise

    # TODO: Remove the note once AMP refuses to start a shard that was never updated (U15).
    # As of AMP 3.0.2 the start is still answered 202, then fails after pulling its container.
    async def create_shard(
        self,
        template_slug: str,
        display_name: str,
        spire_id: Optional[str] = None,
        *,
        description: str = "",
        start_now: bool = False,
        start_on_boot: bool = False,
        credential_id: Optional[str] = None,
    ) -> Shard:
        """Make a shard from a template. It installs nothing until :meth:`ShardModule.update_shard`.

        |coro|

        Endpoint: ``POST /api/shards``

        .. note::
            A shard that was never updated still starts, then fails after pulling its container.

        Parameters
        ----------
        template_slug : :class:`str`
            The template, eg. ``"minecraft-java"``. See :meth:`TemplateModule.get_templates`.
        display_name : :class:`str`
            The shard's name. An empty one gets the template's name.
        spire_id : Union[:class:`str`, None], optional
            The spire to put it on, by default None for the panel's own spire.
        description : :class:`str`, optional
            A description, by default "".
        start_now : :class:`bool`, optional
            If the shard's first update should run at once, and the shard start once it succeeds, or not, by default
            False. A failed or cancelled update starts nothing.
        start_on_boot : :class:`bool`, optional
            If the shard starts when its spire boots or not, by default False.
        credential_id : Union[:class:`str`, None], optional
            A stored secret for the game's download, eg. a Steam login, by default None.

        Returns
        -------
        :class:`Shard`
            The new shard, with the calls that act on it. The rest of AMP's reply is on its :attr:`Shard.infra_settings`,
            :attr:`Shard.app_config`, :attr:`Shard.port_assignments`, :attr:`Shard.port_outcomes` and
            :attr:`Shard.over_licence_limit`.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the template doesn't exist `shards.error.createFailed`. The code doesn't name the cause.

        """
        data: ShardCreateRequest = {
            "templateSlug": template_slug,
            "displayName": display_name,
            "description": description,
            "spireId": spire_id,
            "startNow": start_now,
            "startOnBoot": start_on_boot,
        }

        if credential_id is not None:
            data["credentialId"] = credential_id

        result: ShardCreatedResponse = await self._request(method="POST", path="/api/shards", data=data)
        return self._make_shard(data=result["shard"], created=result)

    async def get_all_shard_endpoints(self) -> dict[str, list[ShardEndpointResponse]]:
        """Get where players reach every shard.

        |coro|

        Endpoint: ``GET /api/shards/endpoints``

        Returns
        -------
        dict[:class:`str`, list[:class:`ShardEndpointResponse`]]
            Each shard's ID to its public ports and addresses. A shard with no address is left out.

        """
        return await self._request(method="GET", path="/api/shards/endpoints")

    async def get_shard(self, shard_id: str) -> Shard:
        """Get one shard.

        |coro|

        Endpoint: ``GET /api/shards/{shard_id}``

        Parameters
        ----------
        shard_id : :class:`str`
            The shard's ID.

        Returns
        -------
        :class:`Shard`
            The shard, with the calls that act on it.

        Raises
        ------
        AMPAPIRequestError
            **404** - If the shard is purged.\n
            **409** - If the shard is deleted `shards.error.deleted`.

        """
        result: ShardResponse = await self._request(method="GET", path=f"/api/shards/{shard_id}")
        return self._make_shard(data=result)

    async def get_shards(self, *, include_deleted: bool = False) -> list[Shard]:
        """Get every shard the logged in user can see.

        |coro|

        Endpoint: ``GET /api/shards``

        .. note::
            A deleted shard answers only :meth:`Shard.restore` and :meth:`Shard.purge`. Any other call on it gets
            409 ``"shards.error.deleted"``.

        Parameters
        ----------
        include_deleted : :class:`bool`, optional
            If deleted shards that aren't purged yet are listed too or not, by default False.

        Returns
        -------
        list[:class:`Shard`]
            The shards, each with the calls that act on it.

        """
        result: list[ShardResponse] = await self._request(method="GET", path="/api/shards", parameters={"includeDeleted": include_deleted})
        return [self._make_shard(data=entry) for entry in result]

    async def get_shards_awaiting_action(self) -> list[ShardAttentionResponse]:
        """Get the shards waiting on a person, eg. at a sign-in prompt or for a licence.

        |coro|

        Endpoint: ``GET /api/shards/attention``

        - A ``"hytale"`` shard whose update waits for a device sign-in is listed with the sign-in URL in `message`.
        - The waiting shard's :attr:`ShardStatus.status` reads :attr:`ShardState.awaiting_user_action`.
        - :meth:`ShardModule.abort_shard_update` ends the sign-in wait.
        - A shard held waiting on its licence or its required settings is listed too, see :attr:`ShardStatus.awaits_person`.

        Returns
        -------
        list[:class:`ShardAttentionResponse`]
            The shards and what they wait for, empty when none are waiting.

        """
        return await self._request(method="GET", path="/api/shards/attention")

    async def purge_shard(self, shard_id: str) -> None:
        """Remove a deleted shard for good, see :meth:`ShardModule.purge_shard`.

        |coro|

        Endpoint: ``POST /api/shards/{shard_id}/purge``

        The panel stops keeping the shard's object, and stops listening to the shard.

        .. warning::
            On a panel updated from an older AMP version, the purge can leave the shard deleted rather than purged, see
            :meth:`ShardModule.purge_shard`.

        Parameters
        ----------
        shard_id : :class:`str`
            The shard's ID.

        """
        await super().purge_shard(shard_id=shard_id)
        # Only once AMP agreed, so a refused purge leaves the object kept
        await self._forget_shard(shard_id=shard_id)

    async def delete_spire(self, spire_id: str, *, force: bool = False) -> None:
        """Remove a spire from the panel, see :meth:`SpireModule.delete_spire`.

        |coro|

        Endpoint: ``DELETE /api/spires/{spire_id}``

        The panel stops keeping the spire's object and the objects of the shards that were on the spire, and stops listening
        to them.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        force : :class:`bool`, optional
            If AMP should remove the spire even when the spire holds shards or not, by default False.

        """
        await super().delete_spire(spire_id=spire_id, force=force)

        spire: Optional[Spire] = self._spires.pop(spire_id, None)
        if spire is not None:
            spire._close_subscriptions()
        for shard_id in [shard.id for shard in self._shards.values() if shard.data["spireId"] == spire_id]:
            await self._forget_shard(shard_id=shard_id)
        # The spire's own joins go too, once no shard on the spire is left
        await self._sync()

    def _make_spire(self, data: SpireResponse) -> Spire:
        """The spire object we keep for `data`'s ID, brought up to date, or a new `spire_class` one we keep from now on."""
        spire: Optional[Spire] = self._spires.get(data["id"])
        if spire is None:
            spire = self.spire_class(module=self, data=data)
            self._spires[spire.id] = spire
        else:
            spire._update_data(data=data)  # pyright: ignore[reportPrivateUsage]
        return spire

    async def get_spire(self, spire_id: str) -> Spire:
        """Get one spire.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`Spire`
            The spire, with the calls that act on it.

        """
        result: SpireResponse = await self._request(method="GET", path=f"/api/spires/{spire_id}")
        return self._make_spire(data=result)

    async def get_spires(self) -> list[Spire]:
        """Get every spire the logged in user can see.

        |coro|

        Endpoint: ``GET /api/spires``

        Returns
        -------
        list[:class:`Spire`]
            The spires, each with the calls that act on it.

        """
        result: list[SpireResponse] = await self._request(method="GET", path="/api/spires")
        return [self._make_spire(data=entry) for entry in result]

    async def get_spire_roster(self) -> list[SpirePresence]:
        """Get every spire's presence: if the spire is online or not, and the AMP version the spire runs.

        |coro|

        Endpoint: ``GET /api/spires/roster``

        The roster carries each spire whole, so the panel's :class:`Spire` objects are brought up to date from it too.

        Returns
        -------
        list[:class:`SpirePresence`]
            The spires, each :attr:`SpirePresence.spire` the panel's :class:`Spire` object.

        """
        result: list[dict[str, Any]] = await self._request(method="GET", path="/api/spires/roster")
        roster: list[SpirePresence] = [SpirePresence(data=entry) for entry in result]
        for presence in roster:
            presence.spire = self._make_spire(data=presence.data["spire"])
        return roster

    async def stop_listening(self) -> None:
        """Close all listeners, streams and `wait_for` calls, on the panel and on its shards and spires, and all hub sockets.

        |coro|

        - `stop_listening` removes the listeners. A logout keeps the listeners, and the listeners resume after the
          next login, see :class:`Hub`.
        - To listen again, add each listener again.
        - Events waiting in a listener's queue are dropped.
        - A stream's loop ends once the stream's waiting events are read.
        - A `wait_for` raises :exc:`ConnectionError`.
        - :meth:`clean_up` and leaving an ``async with`` block call `stop_listening` first.

        """
        for task in list(self._background):
            task.cancel()

        for owner in [self, *self._shards.values(), *self._spires.values()]:
            owner._close_subscriptions()

        # The sockets close first. A `_sync` waiting on AMP's reply then fails at once and lets go of the lock
        for hub in list(self._sockets):
            await self._close_socket(hub=hub)
        async with self._sync_lock:
            for hub in list(self._sockets):
                await self._close_socket(hub=hub)

        self._refused.clear()
        self._seen_shards.clear()
        self._new_shard_states.clear()

    def _hub_panel(self) -> Panel:
        return self

    def _resume_after_login(self) -> None:
        """Open the hub sockets and joins the listeners need again, after a login that follows a logout.

        The session calls this from the login, which has stored its token, so `_sync` logs in no more. A panel with no
        subscription left, eg. after `stop_listening`, opens nothing.
        """
        owners: list[Hub] = [self, *self._spires.values(), *self._shards.values()]
        if not any(owner._subscriptions for owner in owners):
            return
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return
        self._in_background(coroutine=self._sync())

    def _holds_another(self, owner: Hub) -> bool:
        """If the panel holds a different object for this shard or spire ID, as the subscriptions on `owner` would hear no events."""
        held: Optional[Hub] = None
        if isinstance(owner, Shard):
            held = self._shards.get(owner.id)
        elif isinstance(owner, Spire):
            held = self._spires.get(owner.id)
        return held is not None and held is not owner

    def _attach(self, subscription: _Subscription) -> None:
        """Keep `subscription` on its object, and keep the object, for the object's events to reach `subscription`."""
        owner: Hub = subscription.owner
        # A hand-made object the panel doesn't hold yet is kept, as `get_shard` or `get_spire` would keep it
        if isinstance(owner, Shard):
            self._shards.setdefault(owner.id, owner)
        elif isinstance(owner, Spire):
            self._spires.setdefault(owner.id, owner)
        owner._subscriptions.append(subscription)

    def _detach(self, subscription: _Subscription) -> None:
        """Take `subscription` off its object and end it. A subscription already taken off is left as it is."""
        subscriptions: list[_Subscription] = subscription.owner._subscriptions
        if subscription in subscriptions:
            subscriptions.remove(subscription)
        subscription._close()  # pyright: ignore[reportPrivateUsage]

    def _named_join(self, subscription: _Subscription) -> Optional[tuple[str, str]]:
        """The join for the subscription's own shard or spire. A stream or a `wait_for` raises when AMP refuses this join."""
        owner: Hub = subscription.owner
        if isinstance(owner, Shard) and subscription.event in JOINED_SHARD_EVENTS:
            return ("JoinShard", owner.id)
        if isinstance(owner, Spire) and subscription.event == "spire_state":
            return ("JoinSpire", owner.id)
        return None

    async def _subscribe(self, subscription: _Subscription) -> None:
        """Attach a stream's or a `wait_for` call's subscription and send the subscription's joins.

        Raises
        ------
        AMPAPIHubError
            If AMP refuses the join for the subscription's own shard or spire. The subscription is taken off again.

        """
        named: Optional[tuple[str, str]] = self._named_join(subscription=subscription)
        # A named join is tried again, even after a refusal for a wider scope
        if named is not None:
            self._refused.discard(named)
        self._attach(subscription=subscription)
        try:
            refused: dict[tuple[str, str], AMPAPIHubError] = await self._join_for(subscription=subscription)
        except BaseException:
            # eg. cancelled by a timeout mid join. A background `_sync` leaves what the join had sent.
            self._unsubscribe_soon(subscription=subscription)
            raise

        if named is not None and named in refused:
            await self._unsubscribe(subscription=subscription)
            raise refused[named]

    def _subscribe_soon(self, subscription: _Subscription) -> None:
        """Attach a listener's subscription at once, and send its joins in the background."""
        named: Optional[tuple[str, str]] = self._named_join(subscription=subscription)
        if named is not None:
            self._refused.discard(named)
        self._attach(subscription=subscription)
        self._in_background(coroutine=self._join_for(subscription=subscription))

    async def _join_for(self, subscription: _Subscription) -> dict[tuple[str, str], AMPAPIHubError]:
        """List what a spire- or panel-wide subscription covers, then `_sync`. Returns the joins AMP refused."""
        owner: Hub = subscription.owner
        if not isinstance(owner, Shard) and subscription.event in (*JOINED_SHARD_EVENTS, "state"):
            await self.get_shards()
        if owner is self and subscription.event in ("spire_state", "spire_presence"):
            await self.get_spires()
        return await self._sync()

    async def _unsubscribe(self, subscription: _Subscription) -> None:
        """Take a stream's or a `wait_for` call's subscription off, then leave each join no other subscription needs."""
        self._detach(subscription=subscription)
        await self._sync()

    def _unsubscribe_soon(self, subscription: _Subscription) -> None:
        """Take a listener's subscription off at once, then leave each join no other subscription needs in the background."""
        self._detach(subscription=subscription)
        self._in_background(coroutine=self._sync())

    def _scope_shards(self, owner: Hub) -> list[Shard]:
        """What `owner`'s subscriptions cover: the shard itself, each shard on the spire, or all of the panel's shards."""
        if isinstance(owner, Shard):
            return [owner]
        shards: list[Shard] = [shard for shard in self._shards.values() if shard.data.get("deleted") is not True]
        if isinstance(owner, Spire):
            return [shard for shard in shards if shard.data["spireId"] == owner.id]
        return shards

    def _spire_status_holders(self, owner: Hub) -> list[Spire]:
        """The spires in `owner`'s scope whose `state` is current, for a ``"spire_state"`` `wait_for`.

        A :attr:`Spire.state` is current only while the spire socket is open and the spire is joined. A joined spire
        sends its :class:`SpireStatus` every 3 seconds, so a `state` held from before isn't needed otherwise.
        """
        spire_socket: Optional[HubConnection] = self._sockets.get("spire")
        if spire_socket is None or spire_socket.running is False:
            return []
        spires: list[Spire] = [owner] if isinstance(owner, Spire) else list(self._spires.values())
        return [spire for spire in spires if ("JoinSpire", [spire.id]) in spire_socket.joins]

    async def _read_shard_states(self, owner: Hub, waiter: _Waiter) -> None:
        """Read the current :class:`ShardStatus` of each shard in `owner`'s scope from AMP, and give it to `waiter`.

        - A held :attr:`Shard.state` can be from before the shard socket last closed.
        - AMP sends no status for a stopped shard when the socket opens. A read from AMP is current either way.
        - The newer of the read and the held status, by `revision`, becomes the shard's `state`.
        - A shard whose status can't be read is skipped, with a warning.
        """
        shards: list[Shard] = self._scope_shards(owner=owner)
        results: list[ShardStatus | BaseException] = await asyncio.gather(
            *(shard.get_state() for shard in shards),
            return_exceptions=True,
        )
        for shard, result in zip(shards, results, strict=True):
            if isinstance(result, Exception):
                LOGGER.warning(
                    "<%s.%s> | Failed to read a shard's state | ID: %s | Error: %s",
                    __class__.__name__,
                    "_read_shard_states",
                    shard.id,
                    result,
                )
                continue
            if isinstance(result, BaseException):
                raise result

            if shard.state is None or result.revision > shard.state.revision:
                shard.state = result
            waiter._put(data=shard.state)  # pyright: ignore[reportPrivateUsage]

    def _wanted_shards(self) -> dict[str, Shard]:
        """The shards some subscription needs joined, by ID, less the joins AMP refused."""
        owners: list[Hub] = [self, *self._spires.values(), *self._shards.values()]
        wanted: dict[str, Shard] = {}
        for owner in owners:
            if owner._wants(events=JOINED_SHARD_EVENTS):
                wanted.update({shard.id: shard for shard in self._scope_shards(owner=owner)})
        return {shard_id: shard for shard_id, shard in wanted.items() if ("JoinShard", shard_id) not in self._refused}

    def _wanted_spires(self) -> list[str]:
        """The spire IDs some `spire_state` subscription needs joined, less the joins AMP refused."""
        spire_state: frozenset[str] = frozenset(("spire_state",))
        if self._wants(events=spire_state):
            spire_ids: list[str] = list(self._spires)
        else:
            spire_ids = [spire.id for spire in self._spires.values() if spire._wants(events=spire_state)]
        return [spire_id for spire_id in spire_ids if ("JoinSpire", spire_id) not in self._refused]

    async def _sync(self) -> dict[tuple[str, str], AMPAPIHubError]:
        """Open, join, leave and close the hub sockets to match what the listeners, streams and `wait_for` calls need now.

        - The first subscription that needs a join sends it, and the join is left once no subscription needs it.
        - A socket closes once it holds no join and no subscription needs an event that comes without a join.
        - The joins AMP refuses are logged and returned, by ``(target, ID)``.
        """
        async with self._sync_lock:
            owners: list[Hub] = [self, *self._spires.values(), *self._shards.values()]
            shards: dict[str, Shard] = self._wanted_shards()
            # Each `_sync` covers the shards held now. `_shard_state` looks up only a shard that's new since this `_sync`
            self._seen_shards.update(self._shards)
            shard_joins: list[list[Any]] = [[shard.data["tenantId"], shard_id] for shard_id, shard in shards.items()]
            spire_joins: list[list[Any]] = [[spire_id] for spire_id in self._wanted_spires()]
            wants_network: bool = self._wants(events=frozenset(("network_status",))) and ("JoinNetwork", "") not in self._refused
            network_joins: list[list[Any]] = [[]] if wants_network is True else []

            wants_state: bool = any(owner._wants(events=frozenset(("state",))) for owner in owners)
            wants_presence: bool = any(owner._wants(events=frozenset(("spire_presence",))) for owner in owners)
            # A spire-wide subscription hears when the logged in user's move of any shard ends, from the move's task
            wants_task: bool = any(owner._wants(events=frozenset(("task",))) for owner in owners) or self._follows_spire_moves()
            await self._match_socket(hub="shard", needed=bool(shard_joins) or wants_state)
            await self._match_socket(hub="spire", needed=bool(spire_joins) or bool(network_joins) or wants_presence)
            await self._match_socket(hub="tasks", needed=wants_task)

            refused: dict[tuple[str, str], AMPAPIHubError] = {}
            joins: tuple[tuple[str, str, str, list[list[Any]]], ...] = (
                ("shard", "JoinShard", "LeaveShard", shard_joins),
                ("spire", "JoinSpire", "LeaveSpire", spire_joins),
                ("spire", "JoinNetwork", "LeaveNetwork", network_joins),
            )
            for hub, join_target, leave_target, wanted in joins:
                refused.update(await self._match_joins(hub=hub, join_target=join_target, leave_target=leave_target, wanted=wanted))
            return refused

    async def _match_socket(self, hub: str, needed: bool) -> None:
        """Start the `hub` socket when `needed`, or a socket that ended, eg. after a logout. Close it when not `needed`.

        A socket that starts again sends the joins it kept.
        """
        socket: Optional[HubConnection] = self._sockets.get(hub)
        if needed is False:
            if socket is not None:
                await self._close_socket(hub=hub)
            return

        if socket is None:
            socket = SOCKET_CLASSES[hub](panel=self)
            self._sockets[hub] = socket
        if socket.running is False:
            await socket.start()

    async def _match_joins(
        self,
        hub: str,
        join_target: str,
        leave_target: str,
        wanted: list[list[Any]],
    ) -> dict[tuple[str, str], AMPAPIHubError]:
        """Leave the `join_target` joins on the `hub` socket that aren't `wanted`, and join the `wanted` ones it lacks.

        A join AMP refuses is logged as a warning, kept in `_refused`, and returned by ``(target, ID)``.
        """
        socket: Optional[HubConnection] = self._sockets.get(hub)
        if socket is None:
            return {}
        held: list[list[Any]] = [arguments for target, arguments in socket.joins if target == join_target]
        for arguments in held:
            if arguments not in wanted:
                await socket.leave(join_target=join_target, leave_target=leave_target, arguments=arguments)

        refused: dict[tuple[str, str], AMPAPIHubError] = {}
        for arguments in wanted:
            if arguments in held:
                continue
            # A shard's join is `[tenant_id, shard_id]`, a spire's `[spire_id]` and the network's `[]`.
            key: tuple[str, str] = (join_target, arguments[-1] if arguments else "")
            try:
                await socket.join(target=join_target, arguments=arguments)
            except AMPAPIHubError as error:
                self._refused.add(key)
                refused[key] = error
                LOGGER.warning(
                    "<%s.%s> | AMP refused a join | Target: %s | ID: %s | Error: %s",
                    __class__.__name__,
                    "_match_joins",
                    join_target,
                    key[1],
                    error.error,
                )
            except (ConnectionError, TimeoutError) as error:
                LOGGER.warning(
                    "<%s.%s> | Failed to join | Target: %s | ID: %s | Error: %s",
                    __class__.__name__,
                    "_match_joins",
                    join_target,
                    key[1],
                    error,
                )
        return refused

    async def _close_socket(self, hub: str) -> None:
        """Stop the panel's `hub` socket and forget it, along with its joins. The caller holds `_sync_lock`."""
        socket: Optional[HubConnection] = self._sockets.pop(hub, None)
        if socket is not None:
            await socket.stop()

    def _in_background(self, coroutine: Coroutine[Any, Any, Any]) -> None:
        """Run `coroutine` as a task the panel holds until it ends. A task that raises is logged."""
        task: asyncio.Task[None] = asyncio.create_task(coroutine)
        self._background.add(task)
        task.add_done_callback(self._background_done)

    def _background_done(self, task: asyncio.Task[None]) -> None:
        """Forget a finished background task, logging its error if it raised."""
        self._background.discard(task)
        if not task.cancelled() and task.exception() is not None:
            LOGGER.error("<%s.%s> | A hub task raised | Task: %s", __class__.__name__, "_background_done", task, exc_info=task.exception())

    def _shard_owners(self, shard_id: str) -> list[Hub]:
        """The objects whose subscriptions can cover a shard's events: the shard's object, its spire's, then the panel."""
        owners: list[Hub] = []
        shard: Optional[Shard] = self._shards.get(shard_id)
        if shard is not None:
            owners.append(shard)
            spire: Optional[Spire] = self._spires.get(shard.data["spireId"])
            if spire is not None:
                owners.append(spire)
        owners.append(self)
        return owners

    def _follows_new_shards(self) -> bool:
        """If a new shard must be found, as a spire- or panel-wide subscription wants a shard event."""
        events: frozenset[str] = frozenset((*JOINED_SHARD_EVENTS, "state"))
        return self._wants(events=events) or self._follows_spire_moves()

    def _follows_spire_moves(self) -> bool:
        """If each shard's spire must be kept current, as a spire-wide subscription wants a shard event."""
        events: frozenset[str] = frozenset((*JOINED_SHARD_EVENTS, "state"))
        return any(spire._wants(events=events) for spire in self._spires.values())

    def _shard_state(self, state: ShardStatus) -> None:
        """Apply a :class:`ShardStatus` from the shard socket to its shard object, then send it to the subscriptions covering it.

        - A :class:`ShardStatus` whose `revision` isn't above the one the shard object holds is dropped.
        - A shard new since the last `_sync` is looked up first while a wide subscription follows new shards, see
          `_follow_new_shard`.
        - While a spire-wide subscription follows moves, a :class:`ShardStatus` also starts a re-list, see `_relist_soon`.
        """
        # A shard being looked up keeps its newest state until `_follow_new_shard` is done
        if state.shard_id in self._new_shard_states:
            if state.revision > self._new_shard_states[state.shard_id].revision:
                self._new_shard_states[state.shard_id] = state
            return

        if state.shard_id not in self._seen_shards and self._follows_new_shards() is True:
            self._new_shard_states[state.shard_id] = state
            self._in_background(coroutine=self._follow_new_shard(shard_id=state.shard_id))
            return

        shard: Optional[Shard] = self._shards.get(state.shard_id)
        if shard is not None:
            if shard.state is not None and state.revision <= shard.state.revision:
                return
            shard.state = state
        for owner in self._shard_owners(shard_id=state.shard_id):
            owner._emit(event="state", data=state)
        self._relist_soon()

    def _relist_soon(self) -> None:
        """List the shards again in the background, at most once per `_relist_every` seconds, while a spire scope follows moves.

        AMP tells only a joined shard's socket, or the user who moved the shard, that a move ended. A moved shard that
        neither covers shows its new spire in the list.
        """
        if self._follows_spire_moves() is False or time.monotonic() < self._relist_after:
            return
        self._relist_after = time.monotonic() + self._relist_every
        self._in_background(coroutine=self._relist_shards())

    async def _relist_shards(self) -> None:
        """List the shards to bring each shard object's `data` up to the shard's current spire, then `_sync` the spire scopes."""
        try:
            await self.get_shards()
        except Exception as error:  # noqa: BLE001 # A failure only waits for the next re-list, which the next state starts
            LOGGER.warning("<%s.%s> | Failed to list the shards again | Error: %r", __class__.__name__, "_relist_shards", error)
            return
        await self._sync()

    async def _follow_new_shard(self, shard_id: str) -> None:
        """Hold a shard first seen from its :class:`ShardStatus`, listing the shards when the panel doesn't hold it, then `_sync`.

        The newest :class:`ShardStatus` that came meanwhile is delivered after. A shard the list leaves out, eg. a
        deleted or purged shard, is skipped. A failed listing leaves the shard unseen. The shard's next ``"state"`` event tries
        again.
        """
        if shard_id not in self._shards:
            # A purge can't bring a shard back, as the list leaves out deleted shards, eg. the shards whose states
            # "Purge all" sends. Listing all shards is fine, as a new shard is rare.
            try:
                await self.get_shards()
            except Exception as error:  # noqa: BLE001 # The shard's next state tries again
                self._new_shard_states.pop(shard_id, None)
                LOGGER.warning("<%s.%s> | Failed to list the shards | Error: %r", __class__.__name__, "_follow_new_shard", error)
                return

        self._seen_shards.add(shard_id)
        shard: Optional[Shard] = self._shards.get(shard_id)
        if shard is None:
            self._new_shard_states.pop(shard_id, None)
            LOGGER.debug("<%s.%s> | Skipped a shard that isn't listed | Shard ID: %s", __class__.__name__, "_follow_new_shard", shard_id)
            return

        try:
            await self._sync()
        finally:
            newest: Optional[ShardStatus] = self._new_shard_states.pop(shard_id, None)
        if newest is not None:
            self._shard_state(state=newest)

    async def _refresh_shard(self, shard_id: str) -> None:
        """Read the panel's shard object for `shard_id` again after a move, then `_sync`, as a spire's scope may change."""
        shard: Optional[Shard] = self._shards.get(shard_id)
        if shard is None:
            return
        try:
            await shard.refresh()
        except (AMPAPIRequestError, ClientError, TimeoutError) as error:
            LOGGER.warning(
                "<%s.%s> | Failed to read a moved shard again | Shard ID: %s | Error: %s",
                __class__.__name__,
                "_refresh_shard",
                shard_id,
                error,
            )
            return
        await self._sync()

    async def _rejoin_moved_shard(self, shard_id: str) -> None:
        """Send `JoinShard` again for a shard whose move ended, as AMP dropped the join, if a subscription wants the shard."""
        async with self._sync_lock:
            socket: Optional[HubConnection] = self._sockets.get("shard")
            if isinstance(socket, ShardSocket) and shard_id in self._wanted_shards():
                await socket._join_again(shard_id=shard_id)  # pyright: ignore[reportPrivateUsage]

    def _hub_ended(self, hub: str, error: Optional[Exception]) -> None:
        """End the streams and `wait_for` calls whose events come on the `hub` socket, which ended for good. Listeners stay.

        `error` is what AMP refused, or `None` after a logout.
        """
        for owner in [self, *self._spires.values(), *self._shards.values()]:
            for subscription in list(owner._subscriptions):
                if EVENT_HUBS[subscription.event] == hub and subscription._end(error=error) is True:  # pyright: ignore[reportPrivateUsage]
                    owner._subscriptions.remove(subscription)

    def _join_refused(self, target: str, arguments: list[Any], error: AMPAPIHubError) -> None:
        """Remember a join AMP refused on a reconnect, and end the streams and `wait_for` calls that named it."""
        key: tuple[str, str] = (target, arguments[-1] if arguments else "")
        self._refused.add(key)
        for owner in [self, *self._spires.values(), *self._shards.values()]:
            for subscription in list(owner._subscriptions):
                if self._named_join(subscription=subscription) == key and subscription._end(error=error) is True:  # pyright: ignore[reportPrivateUsage]
                    owner._subscriptions.remove(subscription)

    async def _forget_shard(self, shard_id: str) -> None:
        """Drop a shard AMP no longer has, with the subscriptions on it, then leave each join no other subscription needs."""
        shard: Optional[Shard] = self._shards.pop(shard_id, None)
        if shard is not None:
            shard._close_subscriptions()
        await self._sync()

    def _shard_event(self, event: str, shard_id: str, data: Any) -> None:
        """Send a shard's event from the shard socket to the subscriptions on the shard, its spire, then the panel."""
        for owner in self._shard_owners(shard_id=shard_id):
            owner._emit(event=event, data=data)

    def _spire_state(self, state: SpireStatus) -> None:
        """Set :attr:`Spire.state` from the spire socket, then send the :class:`SpireStatus` to the spire's and panel's subscriptions."""
        spire: Optional[Spire] = self._spires.get(state.spire_id)
        if spire is not None:
            spire.state = state
            spire._emit(event="spire_state", data=state)
        self._emit(event="spire_state", data=state)

    def _spire_presence(self, presence: SpirePresence) -> None:
        """Swap a presence's spire for the panel's :class:`Spire` object, then send it to the spire's subscriptions and the panel's."""
        spire: Spire = self._make_spire(data=presence.data["spire"])
        presence.spire = spire
        spire._emit(event="spire_presence", data=presence)
        self._emit(event="spire_presence", data=presence)

    def _task(self, task: RunningTask, *, seeded: bool = False) -> None:
        """Send a task to the subscriptions on the shard or spire it targets, then the panel's.

        A task :class:`TasksSocket` seeded on connect goes to listeners only.
        """
        target: Optional[Hub] = None
        if task.target_type == "Shard":
            target = self._shards.get(task.target_id)
        elif task.target_type == "Spire":
            target = self._spires.get(task.target_id)

        if target is not None:
            target._emit(event="task", data=task, seeded=seeded)
        self._emit(event="task", data=task, seeded=seeded)

        # This task event reports the end of a move the logged in user started, joined or not.
        # A spire scope reads the shard's spire again.
        moved: bool = task.type == "ShardMigration" and task.is_terminal is True and task.target_type == "Shard"
        if moved is True and seeded is False and self._follows_spire_moves() is True:
            self._in_background(coroutine=self._refresh_shard(shard_id=task.target_id))

    async def _history(self, owner: Hub, event: str) -> list[Any]:
        """What AMP already holds for a stream with `history`, in `owner`'s scope, oldest first.

        - ``"console"``: each shard's console history.
        - ``"state"``: each shard's :class:`ShardStatus`, from :meth:`Shard.get_state`.
        - ``"spire_state"``: each spire's :class:`SpireStatus`, from :meth:`Spire.get_state`.
        - ``"task"``: the running tasks aimed at the shard or spire, or all running tasks on the panel.
        - On a spire or the panel, the shards' and spires' calls run a few at a time, and a call that fails is skipped
          with a warning.
        """
        # A stream on one shard raises for its one call. A spire's own `spire_state` stream raises too
        strict: bool = isinstance(owner, Shard) or (isinstance(owner, Spire) and event == "spire_state")
        if event == "console":
            calls: dict[str, Callable[[], Awaitable[Any]]] = {
                shard.id: shard.get_console_history for shard in self._scope_shards(owner=owner)
            }
            histories: list[ConsoleHistory] = await self._fetch_each(calls=calls, strict=strict)
            lines: list[ConsoleLine] = []
            for history in histories:
                lines.extend(history.lines)

            # `seq` rises across all shards on the panel. A line's `timestamp` comes from the game or AMP, out of order.
            return sorted(lines, key=lambda line: line.seq)

        if event == "state":
            return await self._fetch_each(calls={shard.id: shard.get_state for shard in self._scope_shards(owner=owner)}, strict=strict)

        if event == "spire_state":
            spires: list[Spire] = [owner] if isinstance(owner, Spire) else list(self._spires.values())
            return await self._fetch_each(calls={spire.id: spire.get_state for spire in spires}, strict=strict)

        if event == "task":
            tasks: list[RunningTask] = await self.get_running_tasks()
            if isinstance(owner, Shard):
                return [task for task in tasks if task.target_type == "Shard" and task.target_id == owner.id]
            if isinstance(owner, Spire):
                return [task for task in tasks if task.target_type == "Spire" and task.target_id == owner.id]
            return tasks
        return []

    async def _fetch_each(self, calls: dict[str, Callable[[], Awaitable[Any]]], *, strict: bool) -> list[Any]:
        """Run each history call, `_history_parallel` at a time, in the order given.

        With `strict` a failure raises. Without it, a call that fails is logged as a warning and left out.
        """
        limit: asyncio.Semaphore = asyncio.Semaphore(self._history_parallel)
        results: list[Any] = await asyncio.gather(
            *(self._fetch_one(item_id=item_id, call=call, limit=limit, strict=strict) for item_id, call in calls.items()),
        )
        return [result for result in results if result is not None]

    async def _fetch_one(self, item_id: str, call: Callable[[], Awaitable[Any]], limit: asyncio.Semaphore, *, strict: bool) -> Any:
        """Run one history call within `limit`. Without `strict`, a failure gives `None`."""
        async with limit:
            try:
                return await call()
            except Exception as error:
                if strict is True:
                    raise
                LOGGER.warning(
                    "<%s.%s> | Skipped a history that failed | ID: %s | Error: %r",
                    __class__.__name__,
                    "_fetch_one",
                    item_id,
                    error,
                )
                return None
