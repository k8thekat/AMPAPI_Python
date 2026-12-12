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

from typing import Any, Literal, NotRequired, Optional, TypedDict

# The names below are read at run time by `typing.get_type_hints`, so they can't sit under `TYPE_CHECKING`.
from .common import CodedErrorResponse  # noqa: TC001
from .credentials import CredentialResponse  # noqa: TC001
from .settings import SettingSpec  # noqa: TC001

__all__: tuple[str, ...] = (
    "ConsoleHistoryData",
    "ConsoleLineData",
    "DownloadTicketResponse",
    "FileACLChange",
    "FilePrincipal",
    "FileVerb",
    "LifecycleEventData",
    "PortProtocol",
    "ScheduleCatalogResponse",
    "ScheduleCatalogTask",
    "ScheduleCatalogTrigger",
    "ScheduleCondition",
    "ScheduleDefinition",
    "ScheduleEmit",
    "ScheduleExecutionData",
    "ScheduleRefusal",
    "ScheduleRetryPolicy",
    "ScheduleRunResponse",
    "ScheduleStatus",
    "ScheduleStep",
    "ScheduleStepOutcome",
    "ScheduleSwitchCase",
    "ScheduleTaskParameter",
    "ScheduleTrigger",
    "ScheduleWithheld",
    "SettingCandidate",
    "SftpHostKeyFingerprint",
    "ShardAddress",
    "ShardAgentResponse",
    "ShardAppConfig",
    "ShardArchiveInfoResponse",
    "ShardArchiveRequest",
    "ShardAttentionResponse",
    "ShardCloneRequest",
    "ShardCloneResponse",
    "ShardConfigImportResponse",
    "ShardConsoleRequest",
    "ShardCreateRequest",
    "ShardCreatedResponse",
    "ShardCredentialResponse",
    "ShardCustomPort",
    "ShardCustomPortRequest",
    "ShardDetailsRequest",
    "ShardEndpointResponse",
    "ShardExtractRequest",
    "ShardExtractResponse",
    "ShardFileACLResponse",
    "ShardFileContentResponse",
    "ShardFileIgnoresResponse",
    "ShardFileResponse",
    "ShardFileStartResponse",
    "ShardImportResponse",
    "ShardImportSkippedFile",
    "ShardInfraData",
    "ShardInfraSaveResultData",
    "ShardInfraSettingsResponse",
    "ShardManagedFileResponse",
    "ShardMetricsData",
    "ShardMigrationData",
    "ShardMigrationRequest",
    "ShardMigrationTargetResponse",
    "ShardPlayerData",
    "ShardPortAssignments",
    "ShardPortOutcome",
    "ShardPortResponse",
    "ShardResponse",
    "ShardSFTPResponse",
    "ShardScheduleRequest",
    "ShardScheduleResponse",
    "ShardSettingCandidatesResponse",
    "ShardSettingResponse",
    "ShardSleepStatus",
    "ShardSnapshotsData",
    "ShardStateMetrics",
    "ShardStatusData",
    "ShardUpdateResponse",
    "ShardUploadChunkResponse",
    "ShardUploadSessionResponse",
    "ShardUsage",
    "SnapshotData",
    "SnapshotMetaRequest",
    "SnapshotRequest",
    "SnapshotSettingsRequest",
    "SnapshotSettingsResponse",
)


class ConsoleHistoryData(TypedDict):
    """The raw form of a :class:`ConsoleHistory`, from ``GET /api/shards/{id}/console/history``."""

    lines: list[ConsoleLineData]
    hasMore: bool


class ConsoleLineData(TypedDict):
    """The raw form of a :class:`ConsoleLine`, from the shard hub's `ConsoleLine` event and :attr:`ConsoleHistoryData.lines`."""

    streamId: str
    text: str
    timestamp: str
    seq: int
    kind: str
    state: Optional[int]
    "A :class:`ShardState` number."
    success: Optional[bool]
    code: Optional[str]
    params: Optional[dict[str, str]]
    level: Optional[str]
    origin: Optional[str]
    shardId: str
    "The shard's ID, added by the library, as AMP's console line has no shard ID."


class DownloadTicketResponse(TypedDict):
    """A download ticket, from ``POST /api/shards/{id}/files/download-ticket`` and the other ``download-ticket`` routes."""

    ticket: str
    """Sent as the download's `ticket` query parameter. AMP takes a ticket once, from the session that asked for it."""
    expiresAt: str
    """When AMP stops taking the ticket, 60 seconds after it was made."""


class FileACLChange(TypedDict):
    """One change :meth:`ShardModule.set_shard_file_acl` sends, as the web panel sends it."""

    principalId: str
    "A user's or a role's ID, a :attr:`FilePrincipal.id`."
    verb: Literal["read", "write", "delete"]
    state: Literal["allow", "deny", "inherit"]
    """``"inherit"`` clears an explicit state, so the path follows its folder again."""


class FilePrincipal(TypedDict):
    """A user or role and what they may do to a path, from :attr:`ShardFileACLResponse.principals`."""

    id: str
    name: str
    isUser: bool
    verbs: list[FileVerb]


class FileVerb(TypedDict):
    """One action a principal may or may not take on a path, from :attr:`FilePrincipal.verbs`."""

    verb: str
    """``"read"``, ``"write"`` or ``"delete"``."""
    state: str
    """eg. ``"allow"`` or ``"deny"``."""
    explicit: bool
    """If a rule on this path sets the verb's `state` or not.
    - `False` for a state inherited from the folders above."""
    source: Optional[str]
    """The path whose rule sets the verb's `state`, when `explicit` is `True`.
    - `None` when `explicit` is `False`."""
    inheritedState: str
    "What the verb falls back to once this path's own rule is cleared, from the folders above."
    inheritedSource: Optional[str]
    """The folder whose rule gives `inheritedState`, eg. ``"my_folder"``, `None` when no folder's rule gives it."""


class LifecycleEventData(TypedDict):
    """The raw form of a :class:`LifecycleEvent`, from the shard hub's `Lifecycle` event."""

    eventId: str
    shardId: str
    tenantId: str
    kind: int
    "A :class:`LifecycleKind` number."
    state: Optional[int]
    "A :class:`ShardState` number."
    progressPercent: Optional[int]
    gatewayPublicKey: Optional[str]
    taskId: Optional[str]
    stageIndex: Optional[int]
    totalStages: Optional[int]
    subTask: Optional[str]
    version: Optional[str]
    sleepAvailable: Optional[bool]
    agentVersion: Optional[str]
    success: Optional[bool]
    message: Optional[str]
    messageCode: Optional[str]
    messageParams: Optional[dict[str, str]]
    inConsole: Optional[bool]
    onlyIf: Optional[int]
    timestamp: str


class ScheduleCatalogResponse(TypedDict):
    """``GET /api/shards/{id}/schedules/catalog``, the triggers and tasks a shard's schedules can use."""

    triggers: list[ScheduleCatalogTrigger]
    tasks: list[ScheduleCatalogTask]
    commonEmits: list[ScheduleEmit]
    "The values every trigger hands to its steps."


class ScheduleCatalogTask(TypedDict):
    """A task a schedule step can run, from :attr:`ScheduleCatalogResponse.tasks`."""

    id: str
    """The step's `taskType`, eg. ``"power.restart"`` or ``"app.consoleSend"``."""
    category: str
    isAsync: bool
    defaultFailure: str
    """``"Abort"`` or ``"Continue"``."""
    parameters: list[ScheduleTaskParameter]


class ScheduleCatalogTrigger(TypedDict):
    """An event a schedule can wait for, from :attr:`ScheduleCatalogResponse.triggers`."""

    id: str
    """The trigger's `eventType`, eg. ``"player.joined"``."""
    category: str
    emits: list[ScheduleEmit]
    "The values it hands to the schedule's steps."
    label: str
    "A translation key, empty for the built in triggers."
    description: str


class ScheduleCondition(TypedDict):
    """One test an ``"if"`` step makes, from its `conditions`, eg. ``{"value": "{@State}", "operator": "Equals", ...}``."""

    value: str
    """The left side, which can use the trigger's values, eg. ``"{@State}"``."""
    operator: str
    """``"Equals"``, ``"NotEquals"``, ``"Contains"``, ``"NotContains"``, ``"StartsWith"``, ``"EndsWith"``,
    ``"MatchesRegex"``, ``"GreaterThan"``, ``"GreaterOrEqual"``, ``"LessThan"``, ``"LessOrEqual"``, ``"IsEmpty"`` or
    ``"IsNotEmpty"``. The text tests ignore case. A number test on a value that isn't a number doesn't match."""
    comparand: str
    """The right side, unused by ``"IsEmpty"`` and ``"IsNotEmpty"``."""


class ScheduleDefinition(TypedDict):
    """A schedule as it was saved, from :attr:`ShardScheduleResponse.definition`."""

    id: str
    tenantId: str
    shardId: str
    name: str
    description: str
    "Empty when it was made with `None`."
    trigger: ScheduleTrigger
    steps: list[ScheduleStep]
    retryPolicy: ScheduleRetryPolicy
    misfirePolicy: str
    """``"Skip"`` or ``"FireOnce"``."""
    timeout: str
    """A time span, ``"00:30:00"`` when it was made with `None`."""
    enabled: bool
    createdAt: str
    updatedAt: str
    createdByUserId: str
    runAsUserId: str


class ScheduleEmit(TypedDict):
    """A value a trigger hands to the schedule's steps, eg. the user who joined."""

    name: str
    label: str
    "A translation key, or empty."
    description: str


class ScheduleExecutionData(TypedDict):
    """The raw form of a :class:`ScheduleExecution`, from the shard hub's `ScheduleRun` event and a schedule's history."""

    id: str
    scheduleId: str
    tenantId: str
    shardId: str
    eventPayload: Optional[str]
    canonicalFireTime: str
    timeout: str
    queuedAt: str
    startedAt: str
    completedAt: Optional[str]
    status: str
    attemptNumber: int
    workerNode: Optional[str]
    error: Optional[CodedErrorResponse]
    stepOutcomes: list[ScheduleStepOutcome]
    duration: Optional[str]


class ScheduleRefusal(TypedDict):
    """A step AMP refused and skipped on a schedule's latest run, from :attr:`ScheduleStatus.refusal`.

    - eg. a webhook to a private network address, when the schedule's owner lacks ``webhooks.internal``.
    - The refused step's outcome in :attr:`ScheduleExecution.step_outcomes` reads ``"Skipped"``, and its `detail` holds
      the notice.
    - The rest of the run carries on, and the run still reads ``"Succeeded"``.
    - The refusal is audited once.
    """

    notice: CodedErrorResponse
    """Why AMP refused the step, eg. ``"schedule.notice.webhookPrivate"`` with the `host`, `address` and `addresses` in
    its `params`."""
    stepId: str
    """The refused step's `id`.
    - When AMP refuses several steps in a run, it names the first."""


class ScheduleRetryPolicy(TypedDict):
    """How a schedule tries again after a failed run, from :attr:`ScheduleDefinition.retryPolicy`."""

    maxAttempts: int
    initialDelay: str
    """A time span, eg. ``"00:00:05"``."""
    backoffMultiplier: float
    "1.0 waits the same each time, 2.0 doubles the wait each time."
    maxDelay: str


class ScheduleRunResponse(TypedDict):
    """``POST /api/shards/{id}/schedules/{id}/run`` (202)."""

    executionId: str
    "The run's `id` in :class:`ScheduleExecution`."


class ScheduleStatus(TypedDict):
    """How a schedule's last run went, from :attr:`ShardScheduleResponse.status`."""

    scheduleId: str
    lastRunAt: str
    lastRunStatus: str
    """``"Queued"``, ``"Running"``, ``"Succeeded"``, ``"CompletedWithErrors"``, ``"Failed"``, ``"TimedOut"`` or
    ``"Skipped"``."""
    lastError: Optional[CodedErrorResponse]
    """The last run's first error that no step handled, eg. ``"schedule.journal.notRunning"``.
    - Set for a ``"Failed"`` run and a ``"CompletedWithErrors"`` run.
    - `None` for a run that succeeded."""
    lastExecutionId: str
    consecutiveFailures: int
    """How many runs in a row read ``"Failed"``.
    - A ``"CompletedWithErrors"`` run isn't counted."""
    turnedOff: Optional[CodedErrorResponse]
    """Why AMP turned the schedule off, eg. ``"schedule.notice.ownerSuspended"``, `None` while AMP hasn't.
    - The suspended owner's name is `user` in the notice's `params`.
    - AMP turns the schedule off at its first timed run after the owner is suspended. That run reads ``"Failed"`` with
      the same notice as `lastError`, and the schedule's :attr:`ScheduleDefinition.enabled` reads `False`.
    - The schedule stays off until someone who can manage the shard's schedules turns the schedule back on."""
    refusal: Optional[ScheduleRefusal]
    "A step AMP refused and skipped on the latest run, `None` when it refused none."
    refusalAudited: bool
    """If the refusal has been audited since the schedule was last changed.
    - A refusal on every run is audited once."""


# One schedule step, for `ShardScheduleRequest.steps`.
# We use the functional form, as two of its keys are `await` and `else`.
# AMP gives every step an `id` when it is left out. Each `type` uses its own keys, eg.
#    {"type": "task", "taskType": "app.consoleSend", "parameters": {"command": "say hi"}, "await": True}
#    {"type": "if", "conditions": [{"value": "{@State}", "operator": "Equals", "comparand": "Ready"}],
#     "match": "All", "then": [<steps>], "else": [{"type": "stop"}]}
ScheduleStep = TypedDict(
    "ScheduleStep",
    {
        # "task", "if", "switch" or "stop" (which ends the steps it is among).
        "type": str,
        "id": str,
        # A "task" step's keys.
        "taskType": str,
        # Each value is sent as a string, a number included, eg. {"seconds": "1"}.
        # AMP refuses {"seconds": 1} with a 400, saying the value "could not be converted to System.String".
        "parameters": dict[str, Any],
        "await": bool,
        "onSuccess": list["ScheduleStep"],
        "onFailure": list["ScheduleStep"],
        # "Continue" or "Abort", overriding the task's own `defaultFailure`, or `None` for that.
        "failureOverride": Optional[str],
        # An "if" step's keys; `match` is "All" or "Any".
        "conditions": list[ScheduleCondition],
        "match": str,
        "then": list["ScheduleStep"],
        "else": list["ScheduleStep"],
        # A "switch" step's keys. It runs the first case whose test matches `value`, else `default`.
        "value": str,
        "cases": list["ScheduleSwitchCase"],
        "default": list["ScheduleStep"],
    },
    total=False,
)


class ScheduleStepOutcome(TypedDict):
    """The raw form of a :class:`ScheduleStepResult`, how one step of a run went, from :attr:`ScheduleExecutionData.stepOutcomes`."""

    stepId: str
    "The step's `id`, as AMP gave it when the schedule was saved."
    lane: str
    """eg. ``"main"``, or ``"bg:<step id>"`` for the steps an un-awaited task runs after it."""
    status: str
    """``"Succeeded"``, ``"Failed"``, ``"Skipped"`` or ``"NotReached"``."""
    detail: Optional[CodedErrorResponse]
    """What the step did, as a code, eg. ``"schedule.journal.killed"`` for a ``"power.kill"`` step.
    - A ``"task"`` step's outcome, or its error.
    - The branch or case an ``"if"`` or ``"switch"`` step took."""
    startedAt: Optional[str]
    """`None` for a step in a branch the run didn't take, eg. a step of a ``"switch"`` case that didn't match.
    - That step's `status` reads ``"Skipped"``, with `detail` `None`.
    - The ``"switch"`` step itself has its `startedAt`."""
    duration: Optional[str]
    """A time span.
    - `None` for a step in a branch the run didn't take, and for the ``"switch"`` step itself."""


class ScheduleSwitchCase(TypedDict):
    """One case of a ``"switch"`` step, from its `cases`.

    - A case can use any :attr:`ScheduleCondition.operator`, eg. ``"Contains"`` or ``"GreaterThan"``.
    - A case has no `id`, unlike a step.
    - The ``"switch"`` step's :attr:`ScheduleStepResult.detail` names the case that matched, as
      ``"schedule.journal.caseMatched"``. The `detail`'s `params` hold `n`, the case's place in `cases` as a string
      counted from 1, eg. ``{"n": "2"}``.
    """

    operator: str
    "A :attr:`ScheduleCondition.operator`."
    comparand: str
    steps: list[ScheduleStep]
    "What runs when it matches."


class ScheduleTaskParameter(TypedDict):
    """A value a schedule task takes, from :attr:`ScheduleCatalogTask.parameters`."""

    name: str
    """eg. ``"command"`` for ``"app.consoleSend"``."""
    inputType: str
    """eg. ``"template"`` (text that can use the trigger's values) or ``"number"``.
    - A step sends every value as a string, a ``"number"`` included, eg. ``{"seconds": "1"}``.
    - AMP refuses ``{"seconds": 1}`` with a 400."""
    required: bool
    min: Optional[float]
    """The smallest value AMP saves for a number, eg. 1 for ``"flow.wait"``'s ``"seconds"``, `None` for no lower
    limit."""
    max: Optional[float]
    """The largest value AMP saves for a number, eg. 600 for ``"flow.wait"``'s ``"seconds"``, `None` for no upper
    limit."""


class ScheduleTrigger(TypedDict):
    """When a schedule runs, from :attr:`ScheduleDefinition.trigger`.

    :meth:`ShardModule.create_shard_schedule` takes the same shape.
    Each `type` uses its own keys: ``"interval"`` takes `interval`, ``"cron"`` takes `expression` and `timeZoneId`,
    and ``"event"`` takes `eventType`.
    """

    type: str
    """``"interval"``, ``"cron"`` or ``"event"``."""
    interval: NotRequired[str]
    """A time span, eg. ``"01:00:00"``. Runs line up with `anchor`."""
    anchor: NotRequired[str]
    """AMP adds it to an interval, eg. ``"1970-01-01T00:00:00+00:00"``."""
    expression: NotRequired[str]
    """A cron expression, eg. ``"0 3 * * *"``."""
    timeZoneId: NotRequired[str]
    """eg. ``"UTC"``."""
    eventType: NotRequired[str]
    """A :attr:`ScheduleCatalogTrigger.id`, eg. ``"player.joined"``."""


class ScheduleWithheld(TypedDict):
    """A step parameter AMP hides from the caller, from :attr:`ShardScheduleResponse.withheld`, eg. a webhook's `url`."""

    stepId: str
    parameter: str
    """The parameter's name, eg. ``"url"`` or ``"body"``."""


class SettingCandidate(TypedDict):
    """One value a shard setting can take, from :attr:`ShardSettingCandidatesResponse.candidates`."""

    value: str
    """What to set, eg. ``"[Latest]"``."""
    display: str
    """What the web panel shows, eg. ``"26.3"``."""
    fields: dict[str, str]
    "More about the value, eg. its download `url`."


class SftpHostKeyFingerprint(TypedDict):
    """One of a spire's SSH host keys, from :attr:`ShardSFTPResponse.hostKeys`."""

    keyType: str
    """The key's type as SSH names it, eg. ``"ssh-ed25519"`` or ``"ecdsa-sha2-nistp384"``."""
    fingerprint: str
    """The key's SHA256 fingerprint as SSH clients print it, eg. ``"SHA256:..."``."""


class ShardAddress(TypedDict):
    """One address a shard's port is reached at, from :attr:`ShardEndpointResponse.addresses`."""

    reach: str
    """``"Public"`` or ``"Local"``."""
    host: str
    port: int
    showPort: bool
    display: str
    """The address as the web panel shows it, eg. ``"192.0.2.1:25565"``."""
    source: str
    """``"Advertised"`` (the shard's :attr:`ShardInfraSettings.advertised_address`), ``"Published"`` (a publication through
    another spire), ``"Gateway"`` (the shard's gateway), ``"SpirePublicHost"``, ``"SpireAddress"``, ``"ExternalProbe"``
    or ``"LocalAddress"``."""
    uri: Optional[str]
    notes: list[str]
    """Each of ``"NeedsForward"``, ``"Cgnat"``, ``"NoHairpin"``, ``"ViaFront"`` (served by another spire),
    ``"Declared"``, ``"NotReady"`` (its tunnel still connecting) or ``"Paused"`` (a disabled publication)."""
    viaSpireId: Optional[str]
    "The front spire, on a published or gateway address."
    viaSpireName: Optional[str]
    # TODO: Drop the disabled publication sentence once AMP stops reading `Fault` on a disabled endpoint (U26d).
    # As of AMP 3.0.1 a disabled publication's endpoint still reads `Fault` though its tunnel is up.
    tunnelState: Optional[str]
    """eg. ``"Connecting"``, ``"Fault"`` or ``"Ok"`` on a published or gateway address. A disabled publication's
    reads ``"Fault"`` though its tunnel is up."""


class ShardAgentResponse(TypedDict):
    """``GET /api/shards/{id}/agent``, the AMP agent that runs the shard."""

    runningVersion: Optional[str]
    "`None` while the shard is stopped."
    availableVersion: Optional[str]
    "The agent a restart would start, `None` when AMP can't tell."
    outOfDate: bool
    """`True` only for a running shard whose agent is older.
    - `False` whenever either version is unknown."""
    spireId: str
    spireName: str
    spireVersion: Optional[str]
    "The AMP version the shard's spire reports, `None` when it's unknown."
    installationVersion: str
    "The newest AMP version any spire reports."
    spireBehind: bool
    """If the shard's spire runs an older AMP than the rest.
    - The spire then needs updating before a restart can help."""


class ShardAppConfig(TypedDict):
    """A new shard's game settings, from :attr:`ShardCreatedResponse.appConfig`."""

    shardId: str
    tenantId: str
    values: dict[str, str]
    "Each setting's `fieldName` to its value, all strings."
    updatedAt: str
    updatedByUserId: str


class ShardArchiveInfoResponse(TypedDict):
    """``GET /api/shards/{id}/files/archive-info``, what an archive holds."""

    entries: int
    totalSize: int
    "In bytes, unpacked."


class ShardArchiveRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/files/archive``."""

    paths: list[str]
    destination: str


class ShardAttentionResponse(TypedDict):
    """A shard waiting on a person, from ``GET /api/shards/attention``, eg. a game's update waiting for a sign-in."""

    shardId: str
    name: str
    message: str
    """What the shard waits for, as AMP shows it, eg. a sign-in URL or ``"This application's licence must be accepted
    before it can start."``."""


class ShardCloneRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/clone``."""

    newName: str
    content: int
    "A :class:`CloneContent` value."
    targetSpireId: Optional[str]


class ShardCloneResponse(TypedDict):
    """``POST /api/shards/{id}/clone``; the copy appears at once, with `installedAt` `None`."""

    shardId: str
    "The copy's ID."


class ShardConfigImportResponse(TypedDict):
    """``POST /api/shards/{id}/config/import``, the settings read back from a config file."""

    applied: list[str]
    "The settings whose values came from the file."
    excluded: list[str]
    "Settings AMP keeps for itself, eg. ports."
    missing: list[str]
    "Settings the file doesn't have."


class ShardConsoleRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/console``."""

    command: str
    promptReply: bool


class ShardCreatedResponse(TypedDict):
    """``POST /api/shards`` (201), the new shard with its first settings and ports."""

    shard: ShardResponse
    infraSettings: ShardInfraSettingsResponse
    "How the shard runs, read as a :class:`ShardInfraSettings` through :attr:`Shard.infra_settings`."
    appConfig: ShardAppConfig
    ports: ShardPortAssignments
    portOutcomes: list[ShardPortOutcome]
    overLicenceLimit: bool


class ShardCreateRequest(TypedDict):
    """The body of ``POST /api/shards``."""

    templateSlug: str
    displayName: str
    description: str
    spireId: Optional[str]
    "`None` for the panel's own spire."
    startNow: bool
    startOnBoot: bool
    credentialId: NotRequired[str]


class ShardCredentialResponse(TypedDict):
    """``GET /api/shards/{id}/credential``, the stored secret a shard uses, eg. a Steam login."""

    required: bool
    "If the game can only be downloaded by an account that owns it, so an update needs a credential."
    credential: Optional[CredentialResponse]
    """The credential the shard uses, `None` when the shard has no credential. The credential's `username` is there
    only for the user who created the credential."""
    usable: list[CredentialResponse]
    "The credentials the logged in user may give the shard: their own credentials and the public credentials."


class ShardCustomPort(TypedDict):
    """A port a user added to a shard, from :attr:`ShardPortAssignments.customPorts`.

    The port's number is in `assignments`.
    """

    ref: str
    name: str
    protocol: str
    """``"Both"``, ``"TCP"`` or ``"UDP"``."""
    createdAt: str
    createdByUserId: str


class ShardCustomPortRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/ports/custom``."""

    name: str
    protocol: PortProtocol
    port: Optional[int]
    "`None` lets AMP pick a free port."


class ShardDetailsRequest(TypedDict):
    """The body of ``PATCH /api/shards/{id}``. A key left out keeps the shard's value."""

    displayName: NotRequired[str]
    description: NotRequired[str]
    tags: NotRequired[list[str]]


class ShardEndpointResponse(TypedDict):
    """One public port of a shard and where players reach it, from ``GET /api/shards/{id}/endpoints``."""

    portRef: str
    name: str
    "A translation key, or the port's own name."
    port: int
    protocol: str
    isPrimary: bool
    isPublic: bool
    addresses: list[ShardAddress]


class ShardExtractRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/files/extract``."""

    path: str
    destination: Optional[str]
    "`None` for the archive's own folder."
    overwrite: bool


class ShardExtractResponse(TypedDict):
    """``POST /api/shards/{id}/files/extract``, how many files came out of an archive.

    A copy out of an archive answers with a :class:`ShardExtractResponse` too.
    """

    extracted: int
    skippedOnDisk: int
    "Files already there that weren't overwritten, or no longer in the archive."
    skippedDenied: int
    """Files the logged in user may not write at the destination.
    - An archive entry whose path leads out of the destination with ``../`` counts here too."""
    skippedBlocked: int
    "Files of a type the panel blocks."
    skippedManaged: int
    "Files AMP writes itself from the shard's settings."
    examples: list[str]
    """A few of the skipped paths, as the archive names them, eg. ``"../notes.txt"``.
    - The files counted in `skippedOnDisk` aren't listed."""


class ShardFileACLResponse(TypedDict):
    """``GET /api/shards/{id}/files/acl``, who may do what to a path."""

    path: str
    principals: list[FilePrincipal]
    canEdit: bool


class ShardFileContentResponse(TypedDict):
    """``GET /api/shards/{id}/files/content``, a text file's content."""

    content: str


class ShardFileIgnoresResponse(TypedDict):
    """``GET /api/shards/{id}/files/ignore``, the ignored entries among a folder's children."""

    amp: list[str]
    """The ones AMP ignores itself, eg. ``"server.jar"``."""
    user: list[str]
    "The ones a user set, see :meth:`ShardModule.set_shard_file_ignored`."


class ShardFileResponse(TypedDict):
    """One file or folder, from ``GET /api/shards/{id}/files``."""

    path: str
    "Relative to the shard's folder, even when a subfolder is listed."
    name: str
    isDirectory: bool
    isLink: bool
    size: int
    "In bytes."
    modified: str


class ShardFileStartResponse(TypedDict):
    """``GET /api/shards/{id}/files/start``, the folder the web panel's file manager opens at."""

    path: str
    "Relative to the shard's folder, empty for the shard's folder itself."


class ShardImportResponse(TypedDict):
    """``GET /api/shards/{id}/import``, what the import that made the shard brought across."""

    importedAt: str
    sourcePath: str
    "The folder it was imported from, on the spire."
    source: int
    """Where AMP found it, the web panel's numbers: eg. 0 a folder named by hand, 8 LinuxGSM."""
    recovered: int
    refused: int
    nameOrigin: int
    portsMoved: list[ShardPortOutcome]
    """The ports that couldn't be kept, with the old and new numbers and why.
    - eg. a :attr:`ShardPortOutcome.reason` of 2 for a port another server holds."""
    settingsExcluded: list[str]
    """Settings AMP kept for itself, leaving the files' values unused, eg. ``"server-port"``."""
    settingsMissing: list[str]
    """Settings the files didn't have, eg. ``"difficulty"``."""
    # TODO: Check against a live capture; typed from AMP's OpenAPI `ImportChangeRecord` alone (#3-53, #3-56.1z).
    # Every capture has it empty. It needs a setting whose value names a path outside the shard or a program to run.
    # Tried on AMP 3.0.2: a `minecraft-java` import that moved two ports and skipped three files left it empty.
    settingsRefused: list[str]
    "Settings AMP refused, as the value names a path outside the shard or a program to run."
    filesSkipped: list[ShardImportSkippedFile]
    hasAnythingToSay: bool


class ShardImportSkippedFile(TypedDict):
    """A file an import left behind, from :attr:`ShardImportResponse.filesSkipped`."""

    path: str
    """Relative to the server's folder, with forward slashes.
    - A folder on another file system ends in a slash, eg. ``"mnt/"``."""
    reason: str
    """AMP's token for why the file was left behind, eg.:
    - ``"linkLeavesTree"`` for a link to somewhere outside the server's folder.
    - ``"special"`` for a special file, eg. a named pipe.
    - ``"boundary"`` for a folder on another file system, eg. a mount."""


class ShardInfraData(TypedDict):
    """The raw form of a :class:`ShardInfra`, from ``GET /api/shards/{id}/infra``."""

    settings: ShardInfraSettingsResponse
    spireName: str
    spireIsLinux: bool
    containerPolicy: int
    logicalCores: int
    templateOs: int
    supportsSleep: bool
    tracksUsers: bool
    reportsAddresses: bool
    diskEnforcePercent: int
    maxMinimumSessionSeconds: int


class ShardInfraSettingsResponse(TypedDict):
    """A shard's settings for how it runs, as AMP sends them in :attr:`ShardCreatedResponse.infraSettings`.

    - :attr:`Shard.infra_settings` reads them as a :class:`ShardInfraSettings`, which describes each setting.
    - The raw form of a :class:`ShardInfraSettings`, from :attr:`ShardInfraData.settings`.
    """

    shardId: str
    tenantId: str
    startOnBoot: bool
    autoRestartOnCrash: bool
    startupOrder: int
    sleepMode: bool
    advertisedAddress: str
    advertisedAddressIncludesPort: bool
    containerMode: str
    containerImageOverride: Optional[str]
    allowLanAccess: bool
    memoryLimitMb: int
    memoryReservationMb: int
    memorySwapMb: int
    cpuLimit: float
    maxUsersCap: int
    enableAnalytics: bool
    userSpecificData: bool
    minimumSessionTimeForRetention: int
    enableGeoFiltering: bool
    blockedCountries: list[str]
    allowedCountries: list[str]
    blockUnknownCountries: bool
    geoFilterKickMessage: str
    geoFilterKickCommand: str
    diskLimitMb: int
    importConfigFilesFromSftp: bool
    extraEnvironment: dict[str, str]
    updatedAt: str
    updatedByUserId: str


# After `ShardInfraSettingsResponse`, as a base class has to exist first
class ShardInfraSaveResultData(ShardInfraSettingsResponse):
    """The raw form of a :class:`ShardInfraSaveResult`, from ``PATCH /api/shards/{id}/infra``."""

    clampRefused: Optional[CodedErrorResponse]


class ShardManagedFileResponse(TypedDict):
    """One file AMP writes itself from a shard's settings, from ``GET /api/shards/{id}/files/managed``."""

    path: str
    """Relative to the shard's root, eg. ``"server.properties"``."""
    kind: str
    """eg. ``"merged"`` (AMP merges its settings into the file, eg. ``"server.properties"``) or ``"generated"``
    (AMP writes the whole file, eg. ``"eula.txt"``)."""
    importable: bool
    "`True` on a merged file and `False` on a generated one."
    source: str
    """eg. ``"config"``."""
    fieldName: Optional[str]


class ShardMetricsData(TypedDict):
    """The raw form of a :class:`ShardMetrics`, from the shard hub's `Metrics` event and ``GET /api/shards/{id}/metrics``."""

    shardId: str
    tenantId: str
    timestamp: str
    agentVersion: str
    cpuPercent: float
    memoryMb: int
    memoryLimitMb: int
    ioReadKbps: float
    ioWriteKbps: float
    activeUsers: int
    maxUsers: int
    custom: dict[str, float]
    listeningPorts: list[int]


class ShardMigrationData(TypedDict):
    """The raw form of a :class:`ShardMigration`, from the shard hub's `Migration` event and ``GET /api/shards/{id}/migration``."""

    shardId: str
    tenantId: str
    ownerSpireId: str
    runId: str
    sourceDatastoreId: str
    targetDatastoreId: str
    sourceShardId: str
    sourceSpireId: str
    targetSpireId: str
    sourcePath: str
    targetPath: str
    status: int
    "A :class:`MigrationStatus` number."
    filesTotal: int
    filesDone: int
    bytesTotal: int
    bytesDone: int
    error: Optional[str]
    startedAt: str
    finishedAt: Optional[str]
    startedByUserId: str
    startAfterMove: bool
    itemsLeftOut: int
    isActive: bool
    blocksLaunch: bool


class ShardMigrationRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/migration/spire``."""

    targetSpireId: str
    targetDatastoreId: str
    bringBackups: bool
    stopIfRunning: bool
    startAfterMove: NotRequired[bool]
    "Left out, AMP uses `stopIfRunning`."


class ShardMigrationTargetResponse(TypedDict):
    """One datastore a shard could move to, from ``GET /api/shards/{id}/migration/targets``.

    The spire's other datastores, without the one the shard is in.
    """

    id: str
    name: str
    path: str
    """eg. ``"/opt/cubecoders/amp3/data/Datastores/my_store"``."""


class ShardPlayerData(TypedDict):
    """The raw form of a :class:`ShardPlayer`, from the shard hub's player events and ``GET /api/shards/{id}/users``."""

    name: str
    id: str
    sessionId: str
    endpoint: Optional[str]
    joinedAt: str
    idKind: str
    shardId: str
    "The shard's ID, added by the library, as AMP's player has no shard ID."


class ShardPortAssignments(TypedDict):
    """The ports a new shard was given, from :attr:`ShardCreatedResponse.ports`."""

    shardId: str
    tenantId: str
    assignments: dict[str, int]
    """A port's `ref` to its number, eg. ``{"ServerPort": 25565}``."""
    customPorts: list[ShardCustomPort]
    """The ports a user added to the shard.
    - AMP sends it empty when it creates a shard, as a new shard has no custom port yet."""
    privatePortRefs: list[str]
    assignedAt: str
    assignedBySpireId: str


class ShardPortOutcome(TypedDict):
    """How one of a shard's ports was given out.

    From :attr:`ShardCreatedResponse.portOutcomes` and :attr:`ShardImportResponse.portsMoved`.
    """

    ref: str
    requested: Optional[int]
    assigned: int
    reason: int
    """Why the port is what it is, AMP's own numbers: 0 nothing found to keep, 1 kept as it was, 2 taken by another
    server, 3 outside the range AMP hands out, 4 unavailable.
    - A shard made by :meth:`Panel.create_shard` always reads 0, as only an import finds ports to keep.
    - 2 is sent for a port another server holds on an import.
    - 1, 3 and 4 are described in AMP's docs and not seen live."""
    moved: bool


class ShardPortResponse(TypedDict):
    """One of a shard's ports, from ``GET /api/shards/{id}/ports``."""

    ref: str
    """eg. ``"ServerPort"``; a custom port's is ``"Custom"`` and its name without spaces."""
    name: str
    "A translation key for a template's port, the given name for a custom one."
    description: str
    protocol: str
    """``"Both"``, ``"TCP"`` or ``"UDP"``."""
    port: int
    "The port, the first of the block for a port with a `range` over 1."
    range: int
    "How many ports in a row from `port` the shard holds, 1 for a single port."
    isPublic: bool
    custom: bool
    primary: bool


class ShardResponse(TypedDict):
    """One shard, AMP 3's name for an Instance, from ``GET /api/shards``."""

    id: str
    tenantId: str
    displayName: str
    description: str
    name: str
    """A short name made from the first display name.
    - Renaming the shard doesn't change it."""
    templateSlug: str
    displayImageSource: str
    """eg. ``"steam:380840"`` or ``"internal:MinecraftJava"``."""
    spireId: str
    datastoreId: str
    workingDirName: str
    createdByUserId: str
    createdAt: str
    installedAt: Optional[str]
    "`None` until the first update installs the game."
    installedVersion: Optional[str]
    "`None` even after an update."
    startAfterUpdateTaskId: Optional[str]
    tags: list[str]
    suspended: bool
    diskWarningAcked: bool
    deleted: bool
    """A deleted shard stays until it is purged.
    - Most calls on a deleted shard answer 409."""
    deletedAt: Optional[str]


class ShardScheduleRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/schedules`` and ``PUT /api/shards/{id}/schedules/{schedule_id}``."""

    name: str
    description: Optional[str]
    trigger: ScheduleTrigger
    steps: list[ScheduleStep]
    timeout: Optional[str]
    enabled: bool


class ShardScheduleResponse(TypedDict):
    """One of a shard's schedules, from ``GET /api/shards/{id}/schedules``.

    Making or changing a schedule answers with a :class:`ShardScheduleResponse` too.
    ``GET /api/shards/{id}/schedules/{schedule_id}`` answers one alone.
    """

    definition: ScheduleDefinition
    """The schedule. A parameter listed in `withheld` reads ``"[withheld]"``, and sending that back keeps what AMP
    holds."""
    status: Optional[ScheduleStatus]
    "`None` until it has run."
    nextFireTime: Optional[str]
    "`None` while it's off, or for an event trigger."
    withheld: list[ScheduleWithheld]
    """The step parameters AMP hides from a user who can't change schedules, eg. a webhook's `url` and `body`.
    - Empty for a user who can change schedules."""


class ShardSettingCandidatesResponse(TypedDict):
    """``GET /api/shards/{id}/settings/{field}/candidates``, the values a setting can take, eg. game versions."""

    candidates: list[SettingCandidate]
    fetchedAt: str
    failureReason: Optional[str]
    fromCache: bool
    age: str
    "How old the list is, as a time span."


class ShardSettingResponse(TypedDict):
    """One of a shard's game settings and its value, from ``GET /api/shards/{id}/settings``."""

    spec: SettingSpec
    value: str
    """Every value is a string, eg. ``"true"`` or ``"10"``."""


class ShardSFTPResponse(TypedDict):
    """``GET /api/shards/{id}/sftp``, how to reach a shard's files over SFTP."""

    enabled: bool
    host: str
    port: int
    userName: str
    folder: str
    hostKeys: list[SftpHostKeyFingerprint]
    """The SSH host keys of the shard's spire, to check on the first connect.
    - Empty for a shard on another spire than the spire whose API answered the call.
    - AMP doesn't share a spire's host keys with the other spires."""
    hasKeys: bool
    "If the logged in user has an SSH key added, see :meth:`AccountModule.add_ssh_key`."


class ShardSleepStatus(TypedDict):
    """The raw form of a :class:`ShardSleepInfo`, from :attr:`ShardStatusData.sleep`."""

    available: bool
    reason: Optional[str]
    "Why the shard can't sleep, in English. `None` when it can."
    reasonCode: Optional[str]
    """A translation key for `reason`, eg. ``"agent.msg.sleepUnavailable"``."""
    reasonParams: Optional[dict[str, str]]
    reportedAt: str


class ShardSnapshotsData(TypedDict):
    """The raw form of a :class:`ShardSnapshots`, from the shard hub's `Snapshot` event and ``GET /api/shards/{id}/snapshots``."""

    shardId: str
    tenantId: str
    nodes: list[SnapshotData]
    headId: Optional[str]
    settings: SnapshotSettingsResponse
    restoringId: Optional[str]
    restoreStage: int
    "A :class:`SnapshotStage` number."
    restoreProcessed: int
    restoreTotal: int
    restoreOwnerSpireId: str
    restoreRunId: str


class ShardStateMetrics(TypedDict):
    """The raw form of a :class:`ShardStatusMetrics`, from :attr:`ShardStatusData.metrics`. The key names differ from
    :class:`ShardMetricsData`.
    """

    cpuUsagePercent: float
    memoryUsageMB: int
    memoryLimitMB: int
    activeConnections: int
    networkInKBps: int
    networkOutKBps: int
    diskReadKBps: int
    diskWriteKBps: int
    taskQueueLength: int


class ShardStatusData(TypedDict):
    """The raw form of a :class:`ShardStatus`, from the shard hub's `ShardStateChanged` event and ``GET /api/shards/{id}/state``."""

    shardId: str
    tenantId: str
    status: int
    "A :class:`ShardState` number."
    revision: int
    metrics: Optional[ShardStateMetrics]
    lastHeartbeat: str
    activeTaskId: Optional[str]
    processId: Optional[int]
    runningVersion: Optional[str]
    agentVersion: Optional[str]
    lastErrorMessage: Optional[str]
    lastErrorCode: Optional[str]
    lastErrorParams: Optional[dict[str, str]]
    signInUrl: Optional[str]
    statusMessage: Optional[str]
    statusCode: Optional[str]
    statusParams: Optional[dict[str, str]]
    startedAt: Optional[str]
    sleep: Optional[ShardSleepStatus]
    isRunning: bool
    isStopped: bool
    awaitsLicence: bool
    awaitsSettings: bool
    awaitsPerson: bool
    acceptsTraffic: bool
    isBusy: bool


class ShardUpdateResponse(TypedDict):
    """``POST /api/shards/{id}/update`` (202); follow it with :meth:`TaskModule.get_running_tasks`."""

    taskId: str


class ShardUploadChunkResponse(TypedDict):
    """``POST /api/shards/{id}/files/upload-chunk``."""

    received: int
    "How many bytes AMP holds so far, all chunks counted."


class ShardUploadSessionResponse(TypedDict):
    """``POST /api/shards/{id}/files/upload-start``, a chunked upload to send to."""

    sessionId: str
    received: int
    "How many bytes AMP already holds, so an upload can carry on from there."
    via: str
    """eg. ``"direct"``."""


class ShardUsage(TypedDict):
    """One shard's disk use, from :attr:`DatastoreUsage.shards`, or :meth:`ShardModule.get_shard_disk`. A deleted shard stays
    until it is purged.
    """

    kind: str
    """``"Shard"``, ``"Backups"`` or ``"Orphan"``, a folder no shard owns, eg. the copy a move leaves on the old spire.
    An orphan's `shardId` is all zeros and its `displayName` empty."""
    shardId: str
    name: str
    "The shard's folder name in the datastore."
    sizeBytes: int
    "The disk space the folder takes, in bytes."
    deleted: bool
    deletedAt: Optional[str]
    displayName: str
    limitMb: int
    """The shard's disk limit, its :attr:`ShardInfraSettings.disk_limit_mb`.
    - 0 for no limit.
    - 0 too until the next measure after a limit is set."""
    limitLevel: str
    """``"None"``, ``"Warning"``, ``"Critical"`` or ``"Exceeded"``, against `limitMb` once the disk use is measured."""


class SnapshotData(TypedDict):
    """The raw form of a :class:`Snapshot`, from :attr:`ShardSnapshotsData.nodes` and the reply to taking or restoring a snapshot."""

    id: str
    parentId: Optional[str]
    kind: int
    "A :class:`SnapshotKind` number."
    content: int
    "A :class:`SnapshotContent` number."
    trigger: int
    status: int
    "A :class:`SnapshotState` number."
    name: str
    description: str
    sticky: bool
    failure: Optional[CodedErrorResponse]
    skippedFiles: list[str]
    skippedCount: int
    archiveMissing: bool
    archiveUnavailable: bool
    createdAt: str
    createdByUserId: str
    sizeBytes: int
    "The size of the snapshot's zip on disk, in bytes."
    uncompressedBytes: int
    "The size of the files the snapshot captured before compression, in bytes."
    fileCount: int
    ownerSpireId: str
    runId: str
    stage: int
    "A :class:`SnapshotStage` number."
    processedFiles: int
    totalFiles: int
    datastoreId: str
    zipFileName: str


class SnapshotMetaRequest(TypedDict):
    """The body of ``PUT /api/shards/{id}/snapshots/{snapshot_id}/meta``.

    AMP replaces all three, so a field left out or `None` is cleared.
    """

    name: str
    description: str
    sticky: bool


class SnapshotRequest(TypedDict):
    """The body of ``POST /api/shards/{id}/snapshots``."""

    kind: int
    "A :class:`SnapshotKind` value."
    content: int
    "A :class:`SnapshotContent` value."
    name: Optional[str]
    """`None` lets AMP name it, eg. ``"Manual Backup - admin"``."""
    description: Optional[str]
    "`None` or empty lets AMP describe it."
    sticky: bool


class SnapshotSettingsRequest(TypedDict):
    """The body of ``PUT /api/shards/{id}/snapshots/settings``."""

    maxBackupSizeMb: int
    maxTotalStorageMb: int
    stopWhenNoQuiesce: bool


class SnapshotSettingsResponse(TypedDict):
    """``GET /api/shards/{id}/snapshots/settings``, a shard's snapshot limits.

    The raw form of a :class:`SnapshotLimits`, from :attr:`ShardSnapshotsData.settings`.
    """

    maxBackupSizeMb: int
    "0 for no limit."
    maxTotalStorageMb: int
    "0 for no limit."
    stopWhenNoQuiesce: bool


# A custom port's protocol; "Both" is TCP and UDP.
PortProtocol = Literal["TCP", "UDP", "Both"]
