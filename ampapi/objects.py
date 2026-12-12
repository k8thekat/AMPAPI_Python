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

import keyword
import logging
import re
import types
from collections.abc import Mapping
from enum import Enum
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Generic,
    Optional,
    Self,
    TypeVar,
    Union,
    cast,
    dataclass_transform,
    get_args,
    get_origin,
    get_type_hints,
)

# The names below are read at run time by `typing.get_type_hints`, so they can't sit under `TYPE_CHECKING`.
from ._enums import (
    LifecycleKind,
    MigrationStatus,
    ShardContainerMode,
    ShardState,
    SnapshotContent,
    SnapshotKind,
    SnapshotStage,
    SnapshotState,
    TaskState,
    TimeFormat,
    UserExperienceLevel,
)
from ._types import (
    CodedErrorResponse,
    ConsoleHistoryData,
    ConsoleLineData,
    LifecycleEventData,
    NetworkStatusData,
    PreferencesData,
    Principal,
    RunningSubTaskData,
    RunningTaskData,
    ScheduleExecutionData,
    ScheduleStepOutcome,
    ShardInfraData,
    ShardInfraSaveResultData,
    ShardInfraSettingsResponse,
    ShardMetricsData,
    ShardMigrationData,
    ShardPlayerData,
    ShardSleepStatus,
    ShardSnapshotsData,
    ShardStateMetrics,
    ShardStatusData,
    SnapshotData,
    SnapshotSettingsResponse,
    SpireCPU,
    SpireIPAddress,
    SpireJavaRuntime,
    SpirePlatform,
    SpirePresenceData,
    SpireStatusData,
)

if TYPE_CHECKING:
    from .spires import Spire

__all__ = (
    "AMPObject",
    "AMPSettings",
    "CodedError",
    "ConsoleHistory",
    "ConsoleLine",
    "LifecycleEvent",
    "NetworkStatus",
    "Preferences",
    "RunningSubTask",
    "RunningTask",
    "ScheduleExecution",
    "ScheduleStepResult",
    "ShardInfra",
    "ShardInfraSaveResult",
    "ShardInfraSettings",
    "ShardMetrics",
    "ShardMigration",
    "ShardPlayer",
    "ShardSleepInfo",
    "ShardSnapshots",
    "ShardStatus",
    "ShardStatusMetrics",
    "Snapshot",
    "SnapshotLimits",
    "SpireAddress",
    "SpireJava",
    "SpireMachine",
    "SpirePresence",
    "SpireProcessor",
    "SpireStatus",
    "TaskPrincipal",
)

LOGGER: logging.Logger = logging.getLogger(__name__)

# A lower case letter or digit followed by a capital, where camelCase starts a new word.
_WORD_BREAK: re.Pattern[str] = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
# The TypedDict of an object's raw shape, as AMP sends it, which types the object's `data`.
DataT = TypeVar("DataT", bound=Mapping[str, Any])
# The class body default of each `AMPSettings` field, so the typed keyword constructor takes any of them.
# `AMPSettings.__init_subclass__` removes it from the class again, so a field never set has no value to read.
UNSET: Any = object()


def _attribute_name(key: str) -> str:
    """The snake_case attribute :class:`AMPObject` gives a camelCase key, eg. ``"memoryMB"`` becomes ``"memory_mb"``.

    A keyword or ``"data"`` gets a trailing underscore, so it can't hide a statement or the raw dict.
    """
    name: str = _WORD_BREAK.sub("_", key).lower()
    if keyword.iskeyword(name) or name == "data":
        return name + "_"
    return name


class AMPObject(Generic[DataT]):  # noqa: UP046 # `get_type_hints` can't resolve a `class AMPObject[DataT]` parameter on Python 3.12
    """A dict from AMP, unpacked into snake_case attributes, eg. `streamId` becomes `stream_id`.

    Every key is set, declared or not, so nothing AMP sends is lost. A subclass only declares the attributes it knows,
    and those are converted by their annotation: an :class:`AMPObject` subclass, a list of them, or an enum, where a value
    the library doesn't know stays as it came (the same rule as the enum fields elsewhere). Anything else is set as it
    came.

    Each subclass names the TypedDict of its raw shape, eg. :class:`ShardStatus` is an ``AMPObject[ShardStatusData]``. Its
    `data` then reads with AMP's own keys and types, eg. ``status.data["revision"]`` is an int.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    data : Mapping[:class:`str`, Any]
        The dict as AMP sent it.

    Attributes
    ----------
    data : DataT
        The dict as AMP sent it, typed by the subclass's TypedDict.
        - The library doesn't check the dict against the TypedDict, so the attributes hold only what AMP sent.
        - A declared key AMP didn't send isn't set, and reading its attribute raises :class:`AttributeError`.

    """

    data: DataT
    # The attributes `__repr__` shows, the first of these a subclass declares.
    _repr_names: ClassVar[tuple[str, ...]] = ("id", "shard_id", "spire_id", "name", "status", "state", "kind", "online", "text", "code")
    # Each subclass's resolved annotations, worked out on its first object.
    _hints: ClassVar[dict[type[AMPObject[Any]], dict[str, Any]]] = {}

    def __init__(self, data: Mapping[str, Any]) -> None:  # noqa: D107
        # The TypedDict only types the dict for the reader. Any mapping is taken as AMP sent it
        self.data = cast("DataT", data)
        hints: dict[str, Any] = self._type_hints()

        for key, value in data.items():
            name: str = _attribute_name(key=key)
            setattr(self, name, self._convert(hint=hints.get(name, Any), value=value))

    def __repr__(self) -> str:  # noqa: D105
        hints: dict[str, Any] = self._type_hints()
        shown: list[str] = [f"{name}={getattr(self, name)!r}" for name in self._repr_names if name in hints and hasattr(self, name)][:3]
        return f"<{type(self).__name__} {' '.join(shown)}>"

    @classmethod
    def _type_hints(cls) -> dict[str, Any]:
        """The class's annotations, resolved once and kept, as `get_type_hints` reads them at run time."""
        if cls not in AMPObject._hints:
            hints: dict[str, Any] = get_type_hints(cls)
            AMPObject._hints[cls] = {name: hint for name, hint in hints.items() if name not in ("data", "_repr_names", "_hints", "_edits")}

        return AMPObject._hints[cls]

    @classmethod
    def _convert(cls, hint: Any, value: Any) -> Any:
        """`value` turned into what `hint` declares, where it's an :class:`AMPObject`, a list of them or an enum."""
        if value is None:
            return None

        origin: Any = get_origin(hint)
        # `Optional[X]` and `Union[Enum, int]`: we convert with the first member that isn't `None`, `int` or `str`.
        if origin is Union or origin is types.UnionType:
            for member in get_args(hint):
                if member is not type(None) and member is not int and member is not str:
                    return cls._convert(hint=member, value=value)
            return value

        if origin is list and isinstance(value, list):
            item_hint: Any = get_args(hint)[0] if get_args(hint) else Any
            return [cls._convert(hint=item_hint, value=entry) for entry in value]  # pyright: ignore[reportUnknownVariableType]

        # An `AMPSettings` takes keywords for the caller's edits, so AMP's dict goes through `from_data`
        if isinstance(hint, type) and issubclass(hint, AMPSettings) and isinstance(value, Mapping):
            return hint.from_data(data=value)  # pyright: ignore[reportUnknownArgumentType, reportUnknownVariableType]
        if isinstance(hint, type) and issubclass(hint, AMPObject) and isinstance(value, Mapping):
            return hint(data=value)  # pyright: ignore[reportUnknownArgumentType, reportUnknownVariableType]
        if isinstance(hint, type) and issubclass(hint, Enum) and isinstance(value, (int, str)):
            # A number or name the library doesn't know yet stays as AMP sent it.
            try:
                return hint(value)
            except ValueError:
                return value
        return value


@dataclass_transform(kw_only_default=True, eq_default=False)
class AMPSettings(AMPObject[DataT]):
    """Settings an update call sends to AMP, read from AMP's reply or made from keyword arguments.

    .. code-block:: python

        # Read the settings, change a field and send the settings back
        infra: ShardInfra = await shard.get_infra()
        infra.settings.memory_limit_mb = 4096
        await shard.update_infra(settings=infra.settings)

        # Or set only the fields to change, with no read first
        await shard.update_infra(settings=ShardInfraSettings(memory_limit_mb=4096))

    - The object records each field changed after it was made, from a keyword argument or an attribute assigned later.
    - An update call sends only the recorded fields, so a setting another program changed since the read stays as it is.
    - An update call raises :exc:`ValueError` before sending anything when the object has no recorded field.
    - Once AMP accepts the update, the object's recorded fields are cleared, so sending the object again needs a new edit.
    - The library builds the object from AMP's reply through :meth:`from_data`, with every field AMP sent and no field
      recorded.
    - Reading a field that wasn't read from AMP or set raises :exc:`AttributeError`, eg. a field the keyword arguments
      left out.
    - Assigning an attribute that isn't one of the class's fields raises :exc:`AttributeError`, eg. a misspelt name.
    - An object made from keyword arguments has an empty `data`.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    **changes : Any
        The fields to set, by name, eg. `memory_limit_mb=4096`.
        - Each field given is recorded as an edit.

    Raises
    ------
    TypeError
        If a keyword argument isn't one of the class's fields.

    """

    # The names of the fields changed since the object was made or last sent, see `__setattr__`
    _edits: set[str]

    def __init__(self, **changes: Any) -> None:  # noqa: D107
        # The type checker reads the keywords from the subclass's fields, so this check is for a caller it doesn't see
        for name in changes:
            if name not in self._type_hints():
                msg = f"{type(self).__name__}.__init__() got an unexpected keyword argument '{name}'"
                raise TypeError(msg)

        object.__setattr__(self, "data", {})
        object.__setattr__(self, "_edits", set())
        for name, value in changes.items():
            setattr(self, name, value)

    def __init_subclass__(cls) -> None:  # noqa: D105
        super().__init_subclass__()
        # The `UNSET` defaults are only for the type checker, so a field never set reads through `__getattr__` instead
        for name, value in list(vars(cls).items()):
            if value is UNSET:
                delattr(cls, name)

    def clear(self) -> Self:
        """Clear the recent edits of this object."""
        self._edits.clear()
        return self

    # Hidden from the type checker, as either one makes it accept any attribute name, a misspelt one too
    if not TYPE_CHECKING:

        def __getattr__(self, name: str) -> Any:  # noqa: D105
            # Only reached for an attribute the object doesn't have
            if name in self._type_hints():
                msg = f"The <{type(self).__name__}> field '{name}' wasn't read from AMP or set."
                raise AttributeError(msg)
            msg = f"'{type(self).__name__}' object has no attribute '{name}'"
            raise AttributeError(msg)

        def __setattr__(self, name: str, value: Any) -> None:  # noqa: D105
            # `from_data` unpacks AMP's reply before `_edits` exists, so every key AMP sends is set and no field is recorded
            if "_edits" not in self.__dict__:
                object.__setattr__(self, name, value)
                return
            if name not in self._type_hints():
                msg = f"'{type(self).__name__}' object has no attribute '{name}'"
                raise AttributeError(msg)

            object.__setattr__(self, name, value)
            self._edits.add(name)

    @classmethod
    def from_data(cls, data: Mapping[str, Any]) -> Self:
        """Build the object from AMP's dict, unpacked as :class:`AMPObject` does, with no field recorded as an edit.

        Parameters
        ----------
        data : Mapping[:class:`str`, Any]
            The dict as AMP sent it.

        Returns
        -------
        Self
            The object, with every key AMP sent set as an attribute.

        """
        settings: Self = cls.__new__(cls)
        AMPObject.__init__(settings, data=data)  # pyright: ignore[reportUnknownMemberType]
        object.__setattr__(settings, "_edits", set())
        return settings


class CodedError(AMPObject[CodedErrorResponse]):
    """An error AMP builds itself, eg. :attr:`ScheduleExecution.error` or :attr:`Snapshot.failure`.

    .. versionadded:: 6.0.0
    """

    code: str
    """A dotted translation key, eg. ``"shards.error.eulaRequired"``."""
    params: Optional[dict[str, str]]
    """Values for the `code` translation, eg. ``{"setting": "eula"}``.
    - `None` on an error without values."""
    message: str
    "The English text of `code`."


class ConsoleHistory(AMPObject[ConsoleHistoryData]):
    """``GET /api/shards/{id}/console/history``, the console lines, oldest first.

    .. versionadded:: 6.0.0
    """

    lines: list[ConsoleLine]
    has_more: bool
    "If older lines exist, see `before_seq`."


class ConsoleLine(AMPObject[ConsoleLineData]):
    """One console line: the data of a ``"console"`` event (AMP's `ConsoleLine`), and each of :attr:`ConsoleHistory.lines`.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    """The ID of the shard the line came from.
    - The library adds the ID of the shard whose history was read, as AMP sends a history line without a shard ID."""
    stream_id: str
    """eg. ``"main"`` (the game), ``"system"`` (AMP) or ``"update"``."""
    text: str
    timestamp: str
    seq: int
    "Rises with each line, with gaps."
    kind: str
    """eg. ``"line"``, ``"info"``, ``"notice"``, ``"error"`` or ``"marker"``, which marks a :class:`ShardState` change."""
    state: Optional[Union[ShardState, int]]
    "The :class:`ShardState` a marker line announces, `None` on other lines."
    success: Optional[bool]
    "Set on the markers that end a stop or an update."
    code: Optional[str]
    """A translation key for the text, eg. ``"shards.console.marker.stageOf"``."""
    params: Optional[dict[str, str]]
    "Values for the `code` translation."
    level: Optional[str]
    """The game's log level, eg. ``"INFO"``."""
    origin: Optional[str]
    """The game's log source, eg. ``"Server thread"``."""


class LifecycleEvent(AMPObject[LifecycleEventData]):
    """The data of a ``"lifecycle"`` event (AMP's `Lifecycle`): a step in a shard's start, stop or update.

    Each kind fills a few fields and leaves the rest `None`:

    - :attr:`LifecycleKind.state_changed`: `state`, and on some a `message`, eg. ``"Waiting for the shard agent to report in"``.
    - :attr:`LifecycleKind.update_progress`: `task_id`, `stage_index` (from 1), `total_stages`, `progress_percent` and `message`.
    - :attr:`LifecycleKind.information`: the stage's name, with `task_id`, `stage_index` and `total_stages`. An
      :attr:`LifecycleKind.update_progress` event with the same text comes after the `information` event.
    - :attr:`LifecycleKind.update_complete`: `success` and `message`, just before the update's last `state_changed`.
    - :attr:`LifecycleKind.error`: `message`, `message_code` and `message_params`, eg. ``"agent.msg.executableNotFound"``,
      sent with a `state_changed` to :attr:`ShardState.failed_startup`.
    - :attr:`LifecycleKind.gateway_key_published`: `gateway_public_key` on a start through a gateway, and empty on the stop.
    - :attr:`LifecycleKind.startup_progress`: `progress_percent` and `message`, eg. ``"Preparing spawn area"``.
    - :attr:`LifecycleKind.user_action_required`: `state`, `message`, `message_code` and `only_if`, eg.
      ``"shards.error.eulaRequired"`` when a scheduled start is held on the game's licence. The event's `state` reads
      :attr:`ShardState.awaiting_user_action`.
    - :attr:`LifecycleKind.sleep_status`: `sleep_available`, `message`, `message_code` and `message_params`, eg.
      ``"agent.msg.sleepUnavailable"`` on the start of a shard with :attr:`ShardInfraSettings.sleep_mode` on.
    - :attr:`LifecycleKind.notice`: `message` and `message_code`, eg. ``"agent.msg.remoteConsoleConnected"`` on a start. An
      update's notices carry its `task_id` too. A :class:`ConsoleLine` of `kind` ``"notice"`` comes with each notice.

    .. versionadded:: 6.0.0
    """

    event_id: str
    shard_id: str
    tenant_id: str
    kind: Union[LifecycleKind, int]
    "A number the library doesn't know stays a plain int."
    state: Optional[Union[ShardState, int]]
    "The shard's new :class:`ShardState`, on a :attr:`LifecycleKind.state_changed`."
    progress_percent: Optional[int]
    gateway_public_key: Optional[str]
    task_id: Optional[str]
    stage_index: Optional[int]
    total_stages: Optional[int]
    sub_task: Optional[str]
    version: Optional[str]
    sleep_available: Optional[bool]
    agent_version: Optional[str]
    success: Optional[bool]
    "Set on a :attr:`LifecycleKind.update_complete`."
    message: Optional[str]
    """An English sentence, eg. ``"Preparing spawn area"``."""
    message_code: Optional[str]
    """A translation key for the message, eg. ``"shards.msg.launchingAgent"``."""
    message_params: Optional[dict[str, str]]
    in_console: Optional[bool]
    only_if: Optional[int]
    """A number AMP sets on a few events, `None` on the rest.
    - A caller can ignore `only_if`. The number's meaning isn't known, and the library doesn't read the number.
    - Seen as 1 on a :attr:`LifecycleKind.user_action_required`.
    - Seen as 2 on the :attr:`LifecycleKind.state_changed` that :meth:`ShardModule.decline_shard_eula` sends."""
    timestamp: str


class NetworkStatus(AMPObject[NetworkStatusData]):
    """The data of a ``"network_status"`` event (AMP's `NetworkStatus`): a publication, tunnel or gateway changed.

    - Each `kind` sets only the attributes whose descriptions name that `kind`.
    - Reading an attribute AMP didn't send for the event's `kind` raises :exc:`AttributeError`. Check `kind` first, or
      read the attribute with `getattr` and a default.
    - Deleting a publication or gateway sends no ``"network_status"`` event for the publication or gateway itself.

    .. versionadded:: 6.0.0
    """

    kind: str
    """``"publication"``, ``"tunnel"`` or ``"gateway"``."""
    publication_id: str
    "A publication's ID, on `publication`."
    tunnel_id: str
    "A tunnel's ID, on `tunnel`."
    binding_id: str
    "A gateway's ID, on `gateway`."
    state: str
    """A publication's :class:`PublicationState` name or a gateway's :class:`GatewayState` name, eg. ``"Active"``."""
    target_spire_id: str
    "The spire a publication reaches its shard on, all zeros once it's disabled."
    resolved_port: int
    "A publication's port on the shard, 0 once it's disabled."
    tunnel_phase: Optional[str]
    "A publication's tunnel phase, through another spire."
    up: bool
    "If a tunnel is up."
    rtt_ms: float
    "A tunnel's round trip time."
    phase: str
    """A tunnel's phase, eg. ``"Provisioning"``, ``"Connecting"``, ``"AgentRejected"``, ``"Up"`` or ``"Releasing"``."""
    address: str
    """A gateway's address on its tunnel, eg. ``"10.83.0.10"``."""
    fault_spire_id: Optional[str]
    "The spire at fault, on `publication` and `tunnel`."
    error: Optional[str]
    """eg. ``"The file does not exist."`` while a first tunnel's agent is set up."""


class Preferences(AMPSettings[PreferencesData]):
    """The logged in user's web panel preferences, from ``GET /api/users/me/preferences``.

    .. code-block:: python

        # Read the preferences, change a preference and send the preferences back
        preferences: Preferences = await panel.get_preferences()
        preferences.theme = "light"
        await panel.update_preferences(preferences=preferences)

        # Or set only the preferences to change, with no read first
        await panel.update_preferences(preferences=Preferences(theme="light", streamer_mode=True))

        # Or set the preferences back to the web panel's defaults
        await panel.update_preferences(preferences=Preferences.default())

    - :meth:`AccountModule.update_preferences`, :meth:`AccountModule.add_favourite` and
      :meth:`AccountModule.delete_favourite` answer with all of the preferences too.
    - A preference AMP sends as `None` means the web panel's default.
    - :meth:`AccountModule.update_preferences` sends only the preferences changed on the object, and leaves out a
      preference changed to `None`.
    - Reading a preference that wasn't read from AMP or given raises :exc:`AttributeError`.
    - :class:`AMPSettings` says how the object records the changes.

    .. versionadded:: 6.0.0
    """

    theme: Optional[str] = UNSET
    """The web panel's theme: ``"proteus"``, ``"light"``, ``"corporate"``, ``"lcars"``, ``"platinum"`` or ``"high-contrast"``.
    - `None`, ``""`` or a name the web panel doesn't know uses the theme saved in the browser, then the panel's default
      theme, then ``"proteus"``.
    - AMP doesn't check the name."""
    locale: Optional[str] = UNSET
    """The web panel's language code, one of ``"en"``, ``"de"``, ``"fr"`` or ``"nl"``.
    - `None` uses the language saved in the browser, then the browser's own language, then English.
    - Once set, AMP can't set it back to `None`, and ``""`` shows the web panel in English."""
    favourite_app_slugs: list[str] = UNSET
    """The slugs of the logged in user's favourite templates, newest first, eg. ``["teeworlds"]``.
    - The web panel lists the favourites first among the templates.
    - AMP doesn't check the slugs against the templates."""
    pinned_shard_ids: list[str] = UNSET
    "The IDs of the shards pinned to the web panel's overview, in the order they were pinned."
    notify_on_state_change: Optional[bool] = UNSET
    "If the web panel notifies the logged in user when a shard's :attr:`ShardStatus.status` changes or not."
    notify_on_update_available: Optional[bool] = UNSET
    "If the web panel notifies the logged in user when an update is available or not."
    compact_shard_header: Optional[bool] = UNSET
    "If a shard's page shows a compact header without the live graph or not."
    hide_unrouted_shards: Optional[bool] = UNSET
    """If the networking page hides shards that have no route or not.
    - `None` means off."""
    hide_private_ports: Optional[bool] = UNSET
    """If the networking page hides the ports a game doesn't expose publicly or not.
    - `None` means on, as a private port can't be published."""
    file_details_width: Optional[int] = UNSET
    """The width in pixels of the file manager's details pane, `None` for the default width of 300.
    - The web panel keeps the width between 220 and 560 as it reads it, so any number is safe."""
    amp_experience: Optional[Union[UserExperienceLevel, str]] = UNSET
    """How familiar the logged in user said they are with AMP at their first login, `None` if never asked.
    - A name the library doesn't know stays a plain str."""
    show_tutorials: Optional[bool] = UNSET
    """If the web panel offers its guided tutorials or not.
    - AMP sets it at the first login from `amp_experience`: on for new and returning users, off for experienced ones."""
    tutorial_prompt_dismissed: Optional[bool] = UNSET
    """If the logged in user turned down the getting started tutorial for good, or finished it.
    - It stops only the automatic offer. `show_tutorials` still governs each page's tutorial button.
    - `None` or `False` means the web panel still offers the tutorial."""
    tutorials_completed: list[str] = UNSET
    "The IDs of the tutorials the logged in user ran to the end."
    accessibility_hints_enabled: Optional[bool] = UNSET
    """If the web panel shows extra accessibility hints or not, eg. how to work its confirm slider by keyboard.
    - `None` if never asked."""
    onboarding_completed: Optional[bool] = UNSET
    """If the logged in user finished the first login's onboarding or not.
    - `None` or `False` shows the onboarding at the next login."""
    reduced_motion: Optional[bool] = UNSET
    """If the web panel cuts animation that isn't needed or not.
    - It adds to the browser's own reduced motion setting, and either one turns it on.
    - `None` or `False` follows the browser's setting alone."""
    analytics_enabled: Optional[bool] = UNSET
    """If the logged in user agreed to anonymous product analytics or not.
    - `None` or `False` means no analytics."""
    streamer_mode: Optional[bool] = UNSET
    """If the web panel blurs each IP address it shows or not, for streaming or recording the screen.
    - Console and log text is shown as it is."""
    time_format: Optional[Union[TimeFormat, str]] = UNSET
    """How the web panel writes clock times, 12 or 24 hour.
    - `None` reads as :attr:`TimeFormat.system`, which follows the logged in user's language.
    - A name the library doesn't know stays a plain str."""

    @classmethod
    def default(cls) -> Self:
        """Build the preferences the web panel shows a new user, to send through :meth:`AccountModule.update_preferences`.

        .. code-block:: python

            await panel.update_preferences(preferences=Preferences.default())

        - AMP reads a `None` preference as "keep", so each preference is set to the value the web panel shows for `None`.
        - `favourite_app_slugs`, `pinned_shard_ids` and `tutorials_completed` are emptied, so the logged in user's
          favourites and pinned shards go too.
        - `theme` is set to ``""``, which the web panel reads as no theme chosen.
        - `locale` is left out and keeps its value, as AMP can't set it back to `None` and ``""`` shows English.
        - `notify_on_state_change` and `notify_on_update_available` are left out and keep their values, as the web panel
          doesn't use them.

        Returns
        -------
        Self
            The preferences, with each one set recorded as an edit.

        """
        return cls(
            theme="",
            favourite_app_slugs=[],
            pinned_shard_ids=[],
            compact_shard_header=False,
            hide_unrouted_shards=False,
            hide_private_ports=True,
            file_details_width=300,
            amp_experience=UserExperienceLevel.new,
            show_tutorials=False,
            tutorial_prompt_dismissed=False,
            tutorials_completed=[],
            accessibility_hints_enabled=False,
            onboarding_completed=False,
            reduced_motion=False,
            analytics_enabled=False,
            streamer_mode=False,
            time_format=TimeFormat.system,
        )


class RunningSubTask(AMPObject[RunningSubTaskData]):
    """One part of a running task, from :attr:`RunningTask.sub_tasks`, eg. a stage of an update or a server folder of an import.

    .. versionadded:: 6.0.0
    """

    name: str
    """eg. ``"Downloading"`` on an update, or the server folder's name on an import, eg. ``"mcserver"``."""
    name_code: Optional[str]
    progress_percent: int
    is_indeterminate: bool
    message: Optional[str]
    """The part's current step, or why the part failed, eg. ``"This directory no longer exists."``."""
    message_code: Optional[str]
    message_params: Optional[dict[str, str]]
    state: Union[TaskState, int]
    "A number the library doesn't know stays a plain int."
    target_id: Optional[str]


class RunningTask(AMPObject[RunningTaskData]):
    """One long job, eg. a shard update: the data of a ``"task"`` event (AMP's `TaskUpsert`), and each of ``GET /api/running-tasks``.

    - A finished task's result is the task's last ``"task"`` event, the event with `is_terminal` `True`.
        - The `state` of that event says how the task ended, eg. :attr:`TaskState.succeeded` or :attr:`TaskState.failed`.
    - A finished task drops out of the list after a while, see :meth:`TaskModule.get_running_tasks` for how long.
    - :meth:`TaskModule.get_task` reads AMP's own record of a task, with its steps.
    - `action_id`, `causation_action_id` and `correlation_id` hold the ID alone, while `data` keeps AMP's wrapped form,
      ``{"value": "..."}``.

    .. versionadded:: 6.0.0
    """

    id: str
    tenant_id: str
    type: str
    """eg. ``"ApplicationUpdate"``, ``"ShardClone"``, ``"ShardMigration"`` or ``"Snapshot"``."""
    name: str
    """eg. ``"Update my-shard"``; empty on a clone or a move, which name themselves with `name_code`."""
    name_code: Optional[str]
    """A translation key, eg. ``"tasks.migration.move"`` or ``"tasks.migration.clone"``."""
    name_params: Optional[dict[str, str]]
    """Values for the `name_code` translation, eg. the shard's `name`."""
    message: Optional[str]
    "The current step, eg. a download, or why a move failed."
    message_code: Optional[str]
    """A translation key for the step, eg. ``"tasks.migration.stage.preparing"``."""
    message_params: Optional[dict[str, str]]
    progress_percent: int
    is_indeterminate: bool
    state: Union[TaskState, int]
    "A number the library doesn't know stays a plain int."
    is_cancellable: bool
    "`True` on clones and moves, even once finished, and `False` on updates."
    is_primary: bool
    principal: TaskPrincipal
    visibility: int
    target_type: str
    """eg. ``"Shard"``."""
    target_id: str
    correlation_id: str
    causation_action_id: Optional[str]
    action_id: str
    origin: int
    root_principal: TaskPrincipal
    owner_spire_id: str
    "The spire running the task. For a move or a clone, the spire the shard goes to."
    run_id: str
    sub_tasks: list[RunningSubTask]
    "The task's parts, eg. the stages of an update or the server folders of an import, empty on a task without parts."
    started_at: str
    completed_at: Optional[str]
    cancellation_requested_at: Optional[str]
    updated_at: str
    is_terminal: bool
    """If the task has finished.
    - Only a finished task can be dismissed."""
    stale_in_seconds: Optional[int]
    """How many seconds the running task has left to report progress before it counts as stale, eg. 120.
    - The web panel flags a stale task for attention.
    - `None` once the task has finished, and on a task without the countdown, eg. a move or a snapshot."""
    expires_in_seconds: Optional[int]
    """How many seconds until the finished task drops out of :meth:`TaskModule.get_running_tasks`, eg. 6 for a task that
    succeeded and 1800 for a failed task.
    - `None` while the task runs."""

    def __init__(self, data: Mapping[str, Any]) -> None:  # noqa: D107
        super().__init__(data=data)
        # AMP wraps these IDs as `{"value": "..."}`. We keep the bare ID
        for name in ("action_id", "causation_action_id", "correlation_id"):
            wrapped: Any = getattr(self, name, None)
            if isinstance(wrapped, Mapping):
                setattr(self, name, wrapped.get("value"))  # pyright: ignore[reportUnknownMemberType]


class ScheduleExecution(AMPObject[ScheduleExecutionData]):
    """One run of a schedule: the data of a ``"schedule_run"`` event, and each of ``GET .../schedules/{id}/history``.

    A run pushes ``"Running"``, then ``"Succeeded"`` with its `step_outcomes`. A disabled schedule's run only
    pushes ``"Skipped"``.

    .. versionadded:: 6.0.0
    """

    id: str
    schedule_id: str
    tenant_id: str
    shard_id: str
    event_payload: Optional[str]
    """The event that set off an event-triggered run, as a JSON string, eg. ``'{"EventId": ..., "ShardId": ...}'``;
    `None` for a run on a time trigger or a manual one."""
    canonical_fire_time: str
    timeout: str
    queued_at: str
    started_at: str
    completed_at: Optional[str]
    "`None` while it runs."
    status: str
    """``"Queued"``, ``"Running"``, ``"Succeeded"``, ``"CompletedWithErrors"``, ``"Failed"``, ``"TimedOut"`` or
    ``"Skipped"`` (a disabled schedule that was run).
    - A new interval schedule's history gets a ``"Skipped"`` run right after its first run, for a firing that had
      already run."""
    attempt_number: int
    worker_node: Optional[str]
    "The spire that ran it."
    error: Optional[CodedError]
    """The run's first error that no step handled, eg. ``"schedule.journal.notRunning"``.
    - Set for a ``"Failed"`` run and a ``"CompletedWithErrors"`` run.
    - A ``"Skipped"`` run carries why AMP skipped the run, eg. ``"schedule.journal.alreadyFired"``.
    - `None` for a run without such an error."""
    step_outcomes: list[ScheduleStepResult]
    duration: Optional[str]
    "`None` while it runs."


class ScheduleStepResult(AMPObject[ScheduleStepOutcome]):
    """How one step of a schedule's run went, from :attr:`ScheduleExecution.step_outcomes`.

    .. versionadded:: 6.0.0
    """

    step_id: str
    "The step's `id`, as AMP gave it when the schedule was saved."
    lane: str
    """eg. ``"main"``, or ``"bg:<step id>"`` for the steps an un-awaited task runs after it."""
    # TODO: Check `NotReached` once a capture shows one.
    # Its meaning is from AMP's OpenAPI `StepOutcome`, a step that never ran.
    status: str
    """``"Succeeded"``, ``"Failed"``, ``"Skipped"`` or ``"NotReached"``.
    - ``"Skipped"`` for a step in a branch the run didn't take, eg. a step of a ``"switch"`` case that didn't match.
    - ``"NotReached"`` for a step the run never got to."""
    detail: Optional[CodedError]
    """What the step did, as a code, eg. ``"schedule.journal.killed"`` for a ``"power.kill"`` step.
    - The step's outcome when `status` is ``"Succeeded"``.
    - The step's error when `status` is ``"Failed"``, eg. ``"shards.error.eulaRequired"`` for a ``"power.start"`` step.
    - The branch or case an ``"if"`` or ``"switch"`` step took.
    - `None` for a ``"Skipped"`` step."""
    started_at: Optional[str]
    """When the step started.
    - `None` for a ``"Skipped"`` step, in a branch the run didn't take.
    - A ``"switch"`` step has its own `started_at`, even when the run skipped the steps of the cases that didn't match."""
    duration: Optional[str]
    """A time span.
    - `None` for a step in a branch the run didn't take, and for the ``"switch"`` step itself."""


class ShardInfra(AMPObject[ShardInfraData]):
    """How a shard runs and what its spire and template allow, from ``GET /api/shards/{id}/infra``.

    :meth:`ShardModule.update_shard_infra` changes the `settings`.

    .. versionadded:: 6.0.0
    """

    settings: ShardInfraSettings
    spire_name: str
    "The name of the spire the shard runs on."
    spire_is_linux: bool
    "If the shard's spire runs Linux or not."
    container_policy: int
    """The template's container support and preference for each system, as flags, eg. 6.
    - The template's `container_policy` only recommends a :attr:`ShardInfraSettings.container_mode`.
    - AMP runs the shard in the `container_mode` set on the shard, whatever `container_policy` recommends."""
    logical_cores: int
    "The number of logical CPU cores on the shard's spire."
    template_os: int
    "The systems the template runs on, as flags: 1 Windows, 2 Linux."
    supports_sleep: bool
    """If the shard's template can sleep or not.
    - AMP saves :attr:`ShardInfraSettings.sleep_mode` on a template that can't sleep, without an error.
    - A shard whose template can't sleep never sleeps, even with `sleep_mode` on."""
    tracks_users: bool
    """If the game reports players connecting or not.
    - Analytics and geo filtering do nothing on a game that doesn't report players."""
    reports_addresses: bool
    """If the game also reports the address a player connected from or not.
    - Geo filtering and the analytics country breakdown need the address."""
    disk_enforce_percent: int
    """How far into :attr:`ShardInfraSettings.disk_limit_mb` a disk scan counts the shard as over its limit, in percent,
    eg. 105.
    - Past it, AMP also refuses an upload to the shard, from AMP's docs and not seen live."""
    max_minimum_session_seconds: int
    "The most :attr:`ShardInfraSettings.minimum_session_time_for_retention` can be set to, in seconds, eg. 6000."


class ShardInfraSettings(AMPSettings[ShardInfraSettingsResponse]):
    """A shard's settings for how it runs: container, limits, start up, analytics and geo filtering.

    .. code-block:: python

        # Read the settings, change a setting and send the settings back
        infra: ShardInfra = await shard.get_infra()
        infra.settings.memory_limit_mb = 4096
        await shard.update_infra(settings=infra.settings)

        # Or set only the settings to change, with no read first
        await shard.update_infra(settings=ShardInfraSettings(memory_limit_mb=4096, cpu_limit=1.5))

    - :attr:`ShardInfra.settings` holds them, from :meth:`ShardModule.get_shard_infra`.
    - :attr:`Shard.infra_settings` holds the settings a shard was made with.
    - :meth:`ShardModule.update_shard_infra` changes them, sending only the settings changed on the object.
    - Reading a setting that wasn't read from AMP or given raises :exc:`AttributeError`.
    - :class:`AMPSettings` says how the object records the changes.

    .. versionadded:: 6.0.0
    """

    shard_id: str = UNSET
    tenant_id: str = UNSET
    start_on_boot: bool = UNSET
    """If the shard starts when its spire's machine starts or not.
    - With it on, the shard starts whether it was running or stopped when the machine went down.
    - With it off, the shard stays stopped, even if it was running when the machine went down.
    - A restart of AMP alone starts no shard."""
    auto_restart_on_crash: bool = UNSET
    """If AMP restarts the game when it exits without a stop being asked for or not.
    - Only a game that was ready and ran for at least 5 minutes is restarted."""
    startup_order: int = UNSET
    """The order shards start in when their spire's machine starts, lowest first, 100 by default.
    - It orders only the shards with `start_on_boot` on.
    - The shards start one at a time, each once the shard before it is running.
    - Shards with the same order start by name."""
    sleep_mode: bool = UNSET
    """If the shard sleeps while no player is connected or not.
    - While asleep, AMP stops the game and holds its ports, so the shard still shows online.
    - AMP starts the game again when a player tries to connect.
    - It does nothing unless the template can sleep, see :attr:`ShardInfra.supports_sleep`.
    - A change takes effect when the shard next starts."""
    advertised_address: str = UNSET
    """The address players are given for the shard, eg. ``"play.example.com"`` or ``"play.example.com:25565"``.
    - ``""`` lets AMP work out the address itself.
    - AMP hands the address out as it's given, eg. for a domain, an SRV record or a proxy in front of the shard."""
    advertised_address_includes_port: bool = UNSET
    """If AMP adds the shard's port to `advertised_address` or not.
    - `False` suits an SRV record or a proxy, where players connect to the host alone.
    - AMP ignores it when `advertised_address` already has a port."""
    container_mode: Union[ShardContainerMode, str] = UNSET
    """How the shard runs, straight on its spire or in a container.
    - :class:`ShardContainerMode` says what each mode does.
    - A name the library doesn't know stays a plain str."""
    container_image_override: Optional[str] = UNSET
    """The container image to run instead of the template's, `None` for the template's image.
    - An image from AMP's own repository, ``cubecoders/amp3base``, has to name a tag AMP builds, eg.
      ``"docker.io/cubecoders/amp3base:java-25"``.
    - An image from AMP's own repository that AMP doesn't build, eg. a retired tag or a digest, is stored, but the shard
      fails at its next start.
    - AMP pulls an image from any other repository and runs it as given.
    - An image that isn't built for AMP, eg. ``"docker.io/library/debian:trixie-slim"``, fails to start."""
    allow_lan_access: bool = UNSET
    """If the shard's container can reach the spire's local network or not, `False` by default.
    - With it off, a container on a Linux spire reaches only the internet, AMP's bus and the spire's DNS
      resolvers. AMP refuses the private, carrier-grade NAT and link-local address ranges, and the spire's own IPv6
      networks.
    - With it on, the container can reach the other machines on the spire's local network, eg. for a game that needs a
      service there.
    - A change takes effect when the shard's container is made again, at a start after a stop. A restart keeps the
      container, so it keeps the old setting.
    - With it off, AMP applies the filter before anything runs in the container, with the `nft` of the shard's image
      when it's one of AMP's, and of AMP's default image otherwise. If that fails, the update or start is refused with
      `shards.error.containerLanFilterFailed` and the shard isn't started.
    - A native shard isn't filtered, from AMP's docs and not seen live."""
    memory_limit_mb: int = UNSET
    """The shard's memory limit in MiB, 0 for no limit.
    - AMP sets the limit on the container, or on a native shard's systemd unit.
    - AMP stores a negative number without complaint.
    - A container with a negative memory limit runs with no memory limit."""
    memory_reservation_mb: int = UNSET
    """The container's soft memory limit in MiB, 0 for none.
    - AMP refuses a reservation above `memory_limit_mb`.
    - A native shard has no soft memory limit."""
    memory_swap_mb: int = UNSET
    """The container's memory and swap together in MiB.
    - -1 for no limit.
    - 0 for the container runtime's default, about twice `memory_limit_mb`.
    - AMP refuses any other number below `memory_limit_mb`.
    - AMP ignores the swap while `memory_limit_mb` is 0.
    - A native shard has no swap limit."""
    cpu_limit: float = UNSET
    """The shard's CPU limit in cores, eg. 1.5, 0 for no limit.
    - AMP sets the limit on the container, or on a native shard's systemd unit."""
    max_users_cap: int = UNSET
    """The most players AMP lets in at once, whatever the shard's `$MaxUsers` setting says, 0 for no cap.
    - A cap below `$MaxUsers` lowers `$MaxUsers` at once, with the shard running or stopped.
    - A running game's config file keeps the old number, eg. ``max-players`` in a Minecraft ``server.properties``.
    - A cap above `$MaxUsers` leaves `$MaxUsers` as it is.
    - AMP refuses a `$MaxUsers` above the cap, see :meth:`ShardModule.set_shard_settings`.
    - A cap suits hosting that sells a set number of player slots."""
    enable_analytics: bool = UNSET
    """If AMP collects analytics on the players who join or not, where the game reports them.
    - With it off, the shard adds no sessions to analytics."""
    user_specific_data: bool = UNSET
    """If analytics keeps data on each player or not, eg. who plays the most.
    - The players have to be told that analytics is in use.
    - With it off, AMP doesn't look up a player's address, so each session has an unknown country.
    - With it off, player names and IDs are left out too.
    - Turning it on doesn't change the sessions already recorded."""
    minimum_session_time_for_retention: int = UNSET
    "The shortest session in seconds that analytics keeps, to leave out very short sessions."
    enable_geo_filtering: bool = UNSET
    """If AMP blocks players from certain countries or not.
    - AMP sends `geo_filter_kick_command` to the game's console for a player from a country the shard doesn't accept.
    - It needs a game that logs connections with an address and takes a kick command."""
    blocked_countries: list[str] = UNSET
    """The countries to block, as ISO 3166-1 alpha-2 codes, eg. ``["US"]``."""
    allowed_countries: list[str] = UNSET
    """The countries to allow, as ISO 3166-1 alpha-2 codes.
    - An empty list allows every country that isn't in `blocked_countries`."""
    block_unknown_countries: bool = UNSET
    """If AMP also blocks players whose country can't be worked out or not.
    - That includes every player who comes through a published port without a gateway, as the game sees the tunnel's
      address."""
    geo_filter_kick_message: str = UNSET
    """The message a player blocked by geo filtering gets.
    - ``{CountryCode}`` and ``{CountryName}`` are replaced with the player's country."""
    geo_filter_kick_command: str = UNSET
    """The console command that disconnects a player blocked by geo filtering, eg. ``'kick "{UserName}" "{Reason}"'``.
    - ``{UserName}``, ``{UserID}``, ``{Reason}``, ``{CountryCode}`` and ``{CountryName}`` are replaced.
    - ``{Reason}`` is `geo_filter_kick_message`."""
    # TODO: Check the `disk_enforce_percent` threshold against a live disk scan.
    # It's from AMP's OpenAPI `ShardInfraContext.diskEnforcePercent`. The stepped limits of #3-66 fit 100 and 105 alike.
    disk_limit_mb: int = UNSET
    """The disk limit in MB for the shard's folder, 0 for no limit.
    - It holds for a shard in a container and a native shard alike.
    - AMP checks the limit at the spire's disk scans, so the shard can go over it between scans.
    - Near the limit, the shard's `limitLevel` reads ``"Critical"`` in :meth:`ShardModule.get_shard_disk` and
      :meth:`SpireModule.get_spire_usage`.
    - AMP gives no other warning, neither a platform warning nor an entry in :meth:`Panel.get_shards_awaiting_action`.
    - AMP stops the shard at the first disk scan that finds it over the limit.
    - A disk scan counts the shard as over its disk limit once the shard uses :attr:`ShardInfra.disk_enforce_percent`
      percent of the disk limit."""
    import_config_files_from_sftp: bool = UNSET
    """If AMP reads a config file it manages back into the shard's settings when the file is written over SFTP or not.
    - With it on, the change shows in the shard's settings within seconds.
    - With it off, AMP writes the shard's settings over the file's change at the shard's next start."""
    extra_environment: dict[str, str] = UNSET
    """Extra environment variables for the game's process or container, by name.
    - They're added to the template's variables, and these win where both have a name."""
    updated_at: str = UNSET
    "When the settings last changed, an ISO 8601 time."
    updated_by_user_id: str = UNSET
    "The ID of the user who last changed the settings."


class ShardInfraSaveResult(ShardInfraSettings):
    """A shard's settings for how it runs as AMP saved them, from ``PATCH /api/shards/{id}/infra``.

    .. versionadded:: 6.0.0
    """

    # TODO: Check against a live capture; typed from AMP's OpenAPI `ShardInfraSaveResult` alone (#3-56.1z).
    # Every capture has it `None`. It needs a game that refuses to lower its `$MaxUsers`.
    # Tried on AMP 3.0.2: a `maxUsersCap` of 2 on `teeworlds`, `solace-crafting` and `minecraft-java` lowered `$MaxUsers`
    # each time, with it `None`. AMP's text says it's for a template that doesn't let AMP change the setting, and none
    # of the three has `$MaxUsers` read-only.
    clamp_refused: Optional[CodedError] = UNSET
    """Why the game's `$MaxUsers` wasn't lowered to a new `max_users_cap`, eg. ``"shards.error.maxUsersClampRefused"``.
    - `None` when `$MaxUsers` was lowered, or didn't need to be.
    - AMP saves the cap either way."""

    # Only the type checker sees this property. A `data` annotation in the class body would be a field of the keyword constructor
    if TYPE_CHECKING:

        @property
        def data(self) -> ShardInfraSaveResultData: ...  # noqa: D102  # pyright: ignore[reportIncompatibleVariableOverride]


class ShardMetrics(AMPObject[ShardMetricsData]):
    """One sample of a running shard's load: the data of a ``"metrics"`` event (AMP's `Metrics`), and each of ``GET .../metrics``.

    AMP sends a ``"metrics"`` event every 3 seconds while the shard runs.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    tenant_id: str
    timestamp: str
    agent_version: str
    cpu_percent: float
    memory_mb: int
    memory_limit_mb: int
    "0 for no limit."
    io_read_kbps: float
    io_write_kbps: float
    active_users: int
    "-1 when the game doesn't say."
    max_users: int
    "0 when it's unknown or unlimited."
    custom: dict[str, float]
    """The game's own numbers read from its console by the template's regex, by the regex group's name,
    eg. ``{"Lag": 21027}`` from a ``"minecraft-java"`` shard's "Can't keep up!" line.
    - Empty until the console prints a line the regex matches.
    - Each later sample repeats the last value read."""
    listening_ports: list[int]
    "The shard's ports that are listening now."


class ShardMigration(AMPObject[ShardMigrationData]):
    """A shard's latest move: the data of a ``"migration"`` event (AMP's `Migration`), and ``GET /api/shards/{id}/migration``.

    AMP sends a ``"migration"`` event as the counters move, through :attr:`MigrationStatus.copying`, `validating` and
    `awaiting_cleanup`.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    tenant_id: str
    owner_spire_id: str
    "The spire running the move, the target one."
    run_id: str
    "The move's :attr:`RunningTask.run_id` too."
    source_datastore_id: str
    target_datastore_id: str
    source_shard_id: str
    source_spire_id: str
    "All zeros on a move between datastores of one spire."
    target_spire_id: str
    "All zeros on a move between datastores of one spire."
    source_path: str
    """The shard's old folder on a move between datastores of one spire.
    - Empty on a move between spires."""
    target_path: str
    """The shard's folder on the target, eg. ``"/opt/cubecoders/amp3/data/Datastores/Default/my-shard-ef6e621c"``."""
    status: Union[MigrationStatus, int]
    "A number the library doesn't know stays a plain int."
    files_total: int
    """0 while copying and the real count once done.
    - A shard with no files reads 0 throughout."""
    files_done: int
    bytes_total: int
    "0 while copying and the real count once done."
    bytes_done: int
    error: Optional[str]
    """An English sentence on a failed move, eg. ``"The move failed. The server was left stopped on its source spire. ..."``,
    or ``"Cancelled."`` after :meth:`ShardModule.cancel_shard_migration`."""
    started_at: str
    finished_at: Optional[str]
    started_by_user_id: str
    start_after_move: bool
    """If the move starts the shard on the target once it's done: the `start_after_move` it was started with, or else
    its `stop_if_running`. AMP clears it to `False` once it has started the shard, so a finished move that did reads
    `False`."""
    # TODO: Check `items_left_out` once a move skips an item live.
    # The meaning is from the web panel's text, and no move seen live skipped an item.
    items_left_out: int
    """How many items the move's copy skipped, 0 when the copy skipped no items."""
    is_active: bool
    """If the move is still running.
    - `True` only while copying."""
    blocks_launch: bool
    """If the shard can't be started meanwhile.
    - `True` only while copying."""


class ShardPlayer(AMPObject[ShardPlayerData]):
    """A player on a shard: each of ``GET /api/shards/{id}/users``, each of a ``"players"`` event's list, and the data of a
    ``"player_joined"`` or ``"player_left"`` event (AMP's `UserRoster`, `UserJoined` and `UserLeft`).

    A ``"player_left"`` event's data repeats the player's ``"player_joined"`` data, `joined_at` included.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    """The ID of the shard the player is on.
    - The library adds the ID from the event or the call, as AMP sends a player without a shard ID."""
    id: str
    """The player's ID in the game, eg. a Minecraft UUID.
    - `id_kind` says which kind of ID it is.
    - A game that only reports names repeats `name` in `id`, eg. ``"factorio"``."""
    name: str
    session_id: str
    """Empty on ``"minecraft-java"`` and ``"factorio"``."""
    endpoint: Optional[str]
    """The address and port the player connected from, as the shard sees it, `None` when it's not known. Under rootless
    Podman that is the container network's address, eg. ``"10.0.2.100:58590"``, instead of the player's address."""
    joined_at: str
    "When the player joined, an ISO 8601 time."
    id_kind: str
    """What `id` is, eg. ``"minecraft-uuid"``, or ``"name"`` where `id` repeats `name`."""


class ShardSleepInfo(AMPObject[ShardSleepStatus]):
    """A running shard's ability to sleep, and the reason when the shard can't, from :attr:`ShardStatus.sleep`.

    .. versionadded:: 6.0.0
    """

    available: bool
    "`True` when the shard can sleep, as AMP worked out when the shard last started."
    reason: Optional[str]
    "Why the shard can't sleep, in English, `None` when the shard can sleep."
    reason_code: Optional[str]
    """A translation key for `reason`, eg. ``"agent.msg.sleepUnavailable"``."""
    reason_params: Optional[dict[str, str]]
    "Values for the `reason_code` translation."
    reported_at: str


class ShardSnapshots(AMPObject[ShardSnapshotsData]):
    """A shard's snapshots as a tree and any restore in progress: the data of a ``"snapshot"`` event, and ``GET .../snapshots``.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    tenant_id: str
    nodes: list[Snapshot]
    "Each one's `parent_id` links the tree."
    head_id: Optional[str]
    "The newest snapshot."
    settings: SnapshotLimits
    restoring_id: Optional[str]
    restore_stage: Union[SnapshotStage, int]
    restore_processed: int
    restore_total: int
    restore_owner_spire_id: str
    "All zeros when no restore has run."
    restore_run_id: str


class ShardStatus(AMPObject[ShardStatusData]):
    """A shard's :class:`ShardState`, load and errors: the data of a ``"state"`` event, and ``GET /api/shards/{id}/state``.

    - :attr:`Shard.state` holds the latest :class:`ShardStatus` from a ``"state"`` event.
    - :meth:`Shard.get_state` reads a current :class:`ShardStatus` from AMP.
    - AMP sends a ``"state"`` event often, also with an unchanged `status` when only the heartbeat or the metrics moved.

    .. versionadded:: 6.0.0
    """

    shard_id: str
    tenant_id: str
    status: Union[ShardState, int]
    """The shard's :class:`ShardState`, eg. :attr:`ShardState.running_ready`.
    - A number the library doesn't know stays a plain int."""
    revision: int
    metrics: Optional[ShardStatusMetrics]
    "`None` while stopped."
    last_heartbeat: str
    active_task_id: Optional[str]
    # TODO: Reword once AMP reports the process ID and version while running (U40).
    # As of AMP 3.0.2 both are still `None` while a shard runs, in a container or natively.
    # AMP's docs say `processId` is `None` only while the shard is stopped.
    process_id: Optional[int]
    """The game's process ID.
    - AMP sends `None` even while the shard runs, in a container or natively."""
    running_version: Optional[str]
    """The game's version as it runs.
    - AMP sends `None` even while the shard runs, in a container or natively."""
    agent_version: Optional[str]
    last_error_message: Optional[str]
    last_error_code: Optional[str]
    """eg. ``"agent.msg.executableNotFound"``."""
    last_error_params: Optional[dict[str, str]]
    sign_in_url: Optional[str]
    """The https address a game's sign-in prompt asks a person to visit, while the shard waits on the sign-in.
    - AMP sets it only for an address on a host the template names for its sign-in, eg. a ``"hytale"`` shard's update.
    - `None` once the shard stops waiting, and for any other prompt."""
    status_message: Optional[str]
    status_code: Optional[str]
    """eg. ``"shards.msg.launchStage.container"``."""
    status_params: Optional[dict[str, str]]
    started_at: Optional[str]
    sleep: Optional[ShardSleepInfo]
    """If the shard can sleep, as AMP worked out when the shard last started, and why not.
    - Set while a shard with :attr:`ShardInfraSettings.sleep_mode` on runs, once AMP has worked out if the shard can sleep.
    - `None` on a shard with `sleep_mode` off, even while the shard runs. `None` doesn't mean the shard can sleep."""
    is_running: bool
    is_stopped: bool
    awaits_licence: bool
    """If the shard is held waiting on its game's licence or not.

    - A held shard's `status` reads :attr:`ShardState.awaiting_user_action`, and the game doesn't launch.
    - A start no person was waiting on, eg. a schedule's ``"power.start"`` step, holds the shard.
    - :meth:`ShardModule.start_shard` and :meth:`ShardModule.restart_shard` say how each call answers a shard whose
      licence isn't accepted.
    - To release the held shard, accept the licence with :meth:`ShardModule.accept_shard_eula`. The call sets `status`
      back to :attr:`ShardState.stopped`.
    - Accepting the licence doesn't start the shard. Call :meth:`ShardModule.start_shard` after.
    - :meth:`ShardModule.decline_shard_eula` also sets `status` back to :attr:`ShardState.stopped`, without accepting
      the licence.
    """
    awaits_settings: bool
    """If the shard is held waiting for its required settings to be given a value or not.
    - A held shard's `status` reads :attr:`ShardState.awaiting_user_action`, and the game doesn't launch.
    - A held shard's `last_error_code` reads ``"shards.error.settingRequiredBeforeStart"``, with the settings in
      `last_error_params`.
    - A start no person was waiting on, eg. a schedule's ``"power.start"`` step, holds the shard.
    - :meth:`ShardModule.start_shard` and :meth:`ShardModule.restart_shard` say how each call answers a shard with an
      empty required setting.
    - To release the held shard, give each required setting a value with :meth:`ShardModule.set_shard_settings`. The
      call sets `status` back to :attr:`ShardState.stopped`.
    - Saving the values doesn't start the shard. Call :meth:`ShardModule.start_shard` after."""
    awaits_person: bool
    """If the shard is held waiting on a person or not, for its licence (`awaits_licence`) or its required settings
    (`awaits_settings`).
    - A held shard is listed by :meth:`Panel.get_shards_awaiting_action`.
    - It stays `False` while a game's sign-in prompt waits, see `sign_in_url`."""
    accepts_traffic: bool
    is_busy: bool


class ShardStatusMetrics(AMPObject[ShardStateMetrics]):
    """A running shard's load, from :attr:`ShardStatus.metrics`.

    The names differ from :class:`ShardMetrics`:

    - `cpu_usage_percent` is :attr:`ShardMetrics.cpu_percent`.
    - `memory_usage_mb` is :attr:`ShardMetrics.memory_mb`.
    - `memory_limit_mb` is :attr:`ShardMetrics.memory_limit_mb`.
    - `disk_read_kbps` is :attr:`ShardMetrics.io_read_kbps`, rounded down to a whole number.
    - `disk_write_kbps` is :attr:`ShardMetrics.io_write_kbps`, rounded down to a whole number.
    - `network_in_kbps`, `network_out_kbps` and `task_queue_length` have no :class:`ShardMetrics` attribute.

    .. versionadded:: 6.0.0
    """

    cpu_usage_percent: float
    memory_usage_mb: int
    memory_limit_mb: int
    # TODO: Check if `active_connections` matches `ShardMetrics.active_users` once a capture has a player connected.
    # Every 3.0.4 capture read 0 for both.
    active_connections: int
    network_in_kbps: int
    network_out_kbps: int
    disk_read_kbps: int
    disk_write_kbps: int
    task_queue_length: int


class Snapshot(AMPObject[SnapshotData]):
    """One snapshot (a backup), from :attr:`ShardSnapshots.nodes`.

    :meth:`ShardModule.take_shard_snapshot` and :meth:`ShardModule.restore_shard_snapshot` return a :class:`Snapshot`
    too.

    .. versionadded:: 6.0.0
    """

    id: str
    parent_id: Optional[str]
    "The snapshot this one builds on, `None` for the first."
    kind: Union[SnapshotKind, int]
    content: Union[SnapshotContent, int]
    trigger: int
    "eg. 0 (taken by a user) or 3 (the one AMP takes before a restore)."
    status: Union[SnapshotState, int]
    name: str
    description: str
    """AMP fills an empty one, eg. ``"Partial backup of app configuration."``."""
    sticky: bool
    "Doesn't stop a delete."
    failure: Optional[CodedError]
    """Why the snapshot failed, when its `status` is :attr:`SnapshotState.failed`, eg. ``"tasks.snapshot.failed"``.
    - Its `params` carry a `correlationId`, the reference AMP's message gives.
    - `None` for a snapshot that didn't fail."""
    skipped_files: list[str]
    skipped_count: int
    archive_missing: bool
    """If the snapshot's zip is gone from a datastore that is there or not.
    - A datastore that isn't there sets `archive_unavailable` instead."""
    archive_unavailable: bool
    """If the datastore the snapshot's zip was written to isn't there on the shard's spire or not.
    - A datastore whose folder is gone, eg. on a disk that isn't mounted, isn't there.
    - After a move to another spire, a snapshot left on the old spire's datastore isn't there either.
    - The snapshot can't be restored or downloaded until the datastore's folder is back on the spire. AMP then
      sets `archive_unavailable` back to `False` by itself."""
    created_at: str
    created_by_user_id: str
    size_bytes: int
    "The size of the snapshot's zip on disk, in bytes."
    uncompressed_bytes: int
    "The size of the files the snapshot captured before compression, in bytes."
    file_count: int
    owner_spire_id: str
    run_id: str
    stage: Union[SnapshotStage, int]
    processed_files: int
    total_files: int
    datastore_id: str
    zip_file_name: str


class SnapshotLimits(AMPObject[SnapshotSettingsResponse]):
    """A shard's snapshot limits, from :attr:`ShardSnapshots.settings`.

    .. versionadded:: 6.0.0
    """

    max_backup_size_mb: int
    "0 for no limit."
    max_total_storage_mb: int
    "0 for no limit."
    stop_when_no_quiesce: bool


class SpireAddress(AMPObject[SpireIPAddress]):
    """One of the addresses a spire's machine reports, from :attr:`SpireMachine.reported_ips`.

    .. versionadded:: 6.0.0
    """

    address: str
    is_v6: bool
    is_internal: bool
    is_dhcp: Optional[bool]
    is_primary: bool
    is_tunnel: bool
    interface_name: str


class SpireJava(AMPObject[SpireJavaRuntime]):
    """A Java installed on a spire's machine, from :attr:`SpireMachine.installed_java`, for a game that isn't in a container.

    .. versionadded:: 6.0.0
    """

    path: str
    """The Java program, the value a setting takes, eg. ``"/usr/lib/jvm/java-21-openjdk-amd64/bin/java"``, or
    ``"$PATH/java"`` for whichever Java the machine finds at launch."""
    major_version: int
    "eg. 21, or 0 when AMP couldn't tell."
    vendor: str
    """eg. ``"OpenJDK"`` or ``"Adoptium"``, empty when AMP couldn't tell."""
    kind: str
    """``"JDK"`` or ``"JRE"``, empty when AMP couldn't tell.
    - A JRE package can read ``"JDK"``."""
    name: str
    """The install folder's name, eg. ``"java-21-openjdk-amd64"``."""
    is_default: bool
    "If the Java is the one the machine's PATH finds or not."
    is_system_default: bool
    """If the Java is the ``"$PATH/java"`` entry or not.
    - `False` for a fixed install."""
    in_usual_directory: bool
    """`True` when the install is in one of the fixed folders AMP searches on every machine.
    - The folders include ``/usr/lib/jvm`` on Linux and ``Eclipse Adoptium`` under ``Program Files`` on Windows.
    - AMP's docs name only those two folders, and say the list holds other folders like them.
    - `False` for an install found only through the machine's `JAVA_HOME` or `PATH`, and for the ``"$PATH/java"`` entry.
    - When a template names a Java major version, a shard's agent picks an install of that version from the same
      folders.
    - Only an install in one of these folders is sure to be found by the shard's agent."""


class SpireMachine(AMPObject[SpirePlatform]):
    """The machine a spire runs on, from :attr:`SpireStatus.platform`.

    .. versionadded:: 6.0.0
    """

    os: int
    "eg. 2 on Ubuntu."
    architecture: int
    "eg. 1 on x86_64."
    os_name: str
    hardware_name: str
    hostname: str
    cpu: SpireProcessor
    installed_ram_mb: int
    virtualization: int
    "eg. 5 on a QEMU/KVM VM."
    reported_ips: list[SpireAddress]
    installed_java: list[SpireJava]
    "Empty with no Java installed."
    external_ip: str
    "The address the internet sees the machine as, empty when AMP couldn't find the address."
    reachability: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` (needs a port forward) or ``"Cgnat"`` (only a tunnel works)."""
    free_disk_mb: int
    total_disk_mb: int
    free_ram_mb: int
    load_avg_percent: int
    reported_at: str


class SpirePresence(AMPObject[SpirePresenceData]):
    """A spire's presence: the data of a ``"spire_presence"`` event (AMP's `SpirePresence`), and each of ``GET /api/spires/roster``.

    AMP sends a ``"spire_presence"`` event when a spire goes offline or comes back, some seconds after the change, eg.
    about 15 seconds after the spire's AMP stops and about 7 seconds after the spire's AMP starts again.

    .. versionadded:: 6.0.0
    """

    # Declared for pyright only. `AMPObject` sets the dict AMP sent, as `get_type_hints` can't resolve `Spire` at run
    # time. The panel swaps the dict for its `Spire` object.
    if TYPE_CHECKING:
        spire: Spire
        """The panel's :class:`Spire` object for the spire, which :meth:`Panel.get_spire` also returns.
        - The panel brings the :class:`Spire` object's `data` up to date from this presence.
        - ``data["spire"]`` holds AMP's raw record of the spire."""
    online: bool
    "`True` when the spire is online."
    last_seen: Optional[str]
    """When the panel last heard from the spire, an ISO 8601 time.
    - Set while the spire is online too, where `last_seen` reads close to now.
    - `None` if the spire never made contact."""
    version: Optional[str]
    "The AMP version the spire last reported, `None` if it never has."
    behind: bool
    "If the spire runs an older AMP than the panel."
    installation_version: str
    last_seen_age_seconds: Optional[float]
    """How many whole seconds ago the spire was last seen, by the panel's clock.
    - `None` if the spire was never seen."""


class SpireProcessor(AMPObject[SpireCPU]):
    """The processor of a spire's machine, from :attr:`SpireMachine.cpu`.

    .. versionadded:: 6.0.0
    """

    sockets: int
    cores: int
    threads: int
    model_name: str
    vendor: str
    total_cores: int
    total_threads: int


class SpireStatus(AMPObject[SpireStatusData]):
    """A spire's live load: the data of a ``"spire_state"`` event, and ``GET /api/spires/{id}/state``.

    - :attr:`Spire.state` holds the latest :class:`SpireStatus` from a ``"spire_state"`` event.
    - :meth:`Spire.get_state` reads a current :class:`SpireStatus` from AMP.
    - AMP sends a ``"spire_state"`` event every 3 seconds for each joined spire.
    - No ``"spire_state"`` event comes for an offline spire until a :class:`SpirePresence` reports the spire online again.
    - :meth:`SpireModule.get_spire_state` answers an unknown spire ID without an error. The :class:`SpireStatus` the
      call returns reads `online` `False`, with zeros and no `platform`.

    .. versionadded:: 6.0.0
    """

    spire_id: str
    online: bool
    last_heartbeat: str
    shard_count: int
    cpu_usage_percent: float
    memory_used_mb: int
    memory_total_mb: int
    network_in_kbps: float
    network_out_kbps: float
    disk_active_percent: Optional[float]
    bus_latency_ms: float
    platform: Optional[SpireMachine]
    report_age_seconds: Optional[float]
    """How many seconds ago the answering spire received the full report of `spire_id`'s spire, by the answering spire's clock.
    - The answering spire is the spire whose API answered the call. Any enrolled spire serves the panel API, so the
      answering spire can be any enrolled spire.
    - The figures come from that report.
    - `None` before the answering spire has received a report."""
    report_stale: bool
    """If the spire's latest full report is older than the panel allows or not.
    - With it `True`, the figures and `platform` may be out of date."""


class TaskPrincipal(AMPObject[Principal]):
    """Who or what acted on a running task, from :attr:`RunningTask.principal` and :attr:`RunningTask.root_principal`.

    .. versionadded:: 6.0.0
    """

    kind: int
    "eg. 0 for a user and 1 for AMP itself."
    user_id: Optional[str]
    "The ID of the user who acted, when `kind` is 0."
    user_display_name: Optional[str]
    "The name of the user who acted, when `kind` is 0."
    on_behalf_of_user_id: Optional[str]
    on_behalf_of_user_display_name: Optional[str]
    system_source: Optional[str]
    """The part of AMP that acted, eg. ``"Auth"``, ``"Reconciler"`` or ``"SpireHost"``, when `kind` is 1."""
    access_token_id: Optional[str]
    """The ID of the access token the action came through, `None` for an action not taken by token.
    - The actor is still `user_id`, the account the token acts as."""
    access_token_name: Optional[str]
    "The access token's name when the action was taken, `None` for an action not taken by token."
    access_token_minted_by: Optional[str]
    "The ID of the user who made the access token, `None` for an action not taken by token."
    access_token_minted_by_name: Optional[str]
    """The username of the user who made the access token, as it was when the token was made.
    - `None` for an action not taken by token."""
    service_account: bool
    """If `user_id` was a service account when the action was taken or not.
    - A service account's action over SFTP with an SSH key carries no access token, so only `service_account` shows
      the action was a service account's."""
