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

from typing import NotRequired, Optional, TypedDict

# The names below are read at run time by `typing.get_type_hints`, so they can't sit under `TYPE_CHECKING`.
from .settings import SettingSpec  # noqa: TC001

__all__: tuple[str, ...] = (
    "TemplateConfigFile",
    "TemplateConfigSection",
    "TemplateConsole",
    "TemplateEvent",
    "TemplateLifecycle",
    "TemplateManagement",
    "TemplateMetadata",
    "TemplatePort",
    "TemplatePortReferences",
    "TemplateResponse",
    "TemplateSourceResponse",
    "TemplateSyncResponse",
    "TemplateUpdateStage",
    "TemplateVersionSource",
)


class TemplateConfigFile(TypedDict):
    """A config file AMP writes the settings into, from :attr:`TemplateResponse.configFileMappings`."""

    configFile: str
    configFileTemplate: str
    configFormat: str
    """eg. ``"{0}={1}"``."""
    configFormatRegex: str
    configHeaderFormat: str
    configHeaderRegex: str
    configType: str
    """eg. ``"ini"``, ``"json"``, ``"kvp"`` or ``"template"``."""
    configEncoding: str
    autoMap: bool
    importable: bool
    subsections: list[TemplateConfigSection]


class TemplateConfigSection(TypedDict):
    """One section of a config file, from :attr:`TemplateConfigFile.subsections`."""

    heading: str
    settingMappings: dict[str, str]
    "A key in the file to a setting's `fieldName`."
    autoMap: bool


class TemplateConsole(TypedDict):
    """How AMP reads a game's console, from :attr:`TemplateResponse.console`. Most are regular expressions."""

    filterMatchRegex: str
    filterMatchReplacement: str
    throwawayMessageRegex: str
    appReadyRegex: str
    serverAuthURLPromptRegex: str
    serverAuthAckRegex: str
    userJoinRegex: str
    userIdKind: str
    """eg. ``"steam64"``, ``"minecraft-uuid"`` or empty."""
    userLeaveRegex: str
    userChatRegex: str
    preConnectRegex: str
    connectIPRegex: str
    updateAvailableRegex: str
    metricsRegex: str
    downloadProgressRegex: str
    startupProgressRegex: str
    logRegex: str
    suppressLogAtStart: bool
    activateLogRegex: str
    commandTriggers: dict[str, str]
    "A console line pattern to the command AMP answers it with."


class TemplateEvent(TypedDict):
    """A game event a schedule can wait for, from :attr:`TemplateResponse.events`."""

    id: str
    name: str
    "A translation key."
    description: str
    expression: str
    "The console line pattern that raises it."
    paramMap: dict[str, dict[str, str]]
    "Each value the event hands on, to its `name` and `description` translation keys."


class TemplateLifecycle(TypedDict):
    """How AMP starts, stops and sleeps a game, from :attr:`TemplateResponse.lifecycle`."""

    rootDir: str
    baseDirectory: str
    executableWin: str
    executableLinux: str
    executableContainer: str
    workingDir: str
    compatibility: int
    linuxCommandLineArgs: str
    windowsCommandLineArgs: str
    commandLineArgs: str
    commandLineParameterFormat: str
    commandLineParameterDelimiter: str
    rapidStartup: bool
    applicationReadyMode: int
    applicationReadyTimeoutSeconds: int
    monitorChildProcessName: str
    monitorDirectChildOnly: bool
    supportsUniversalSleep: bool
    wakeupMode: int
    sleepOnStart: bool
    sleepDelayMinutes: int
    sleepDozeDelayMinutes: int
    sleepStartThresholdSeconds: int
    steamUpdateAnonymousLogin: int
    exitMethod: int
    exitMethodWindows: int
    startupAuthenticationRequired: bool
    exitTimeout: int
    "How many seconds a stop waits for the game to exit before killing it."
    exitString: str
    """The console command that stops the game, eg. ``"stop"``."""
    exitFile: str
    # TODO: Drop the update sentence once AMP quiesces the game before an update's stop (U14).
    # As of AMP 3.0.2 an update still stops a running `minecraft-java` shard with no `save-off` or `save-all flush`.
    quiescenceCommand: str
    """Commands sent before a stop or snapshot, split by ``;``, eg. ``"save-off;save-all flush"``.
    - As of AMP 3.0.2 they aren't sent when an update stops the game, so only the game's own stop command saves its
      data."""
    dequiescenceCommand: str
    quiesceAckRegex: str
    quiesceSettleDelayMilliseconds: int


class TemplateManagement(TypedDict):
    """How AMP talks to a game, from :attr:`TemplateResponse.management`."""

    hasWriteableConsole: bool
    hasReadableConsole: bool
    udpLogger: bool
    supportsLiveSettingsChanges: bool
    liveSettingChangeCommandFormat: str
    adminMethod: int
    remoteAdminPassword: str
    useRandomAdminPassword: bool
    persistRandomPassword: bool
    rconConnectDelaySeconds: int
    rconHeartbeatMinutes: float
    rconHeartbeatCommand: str
    ignoreSTDOUTAfterRCON: bool
    rconSelectIPMethod: int
    telnetLoginFormat: str
    telnetNewLineType: int
    tailLogFilePath: str
    applicationIPBinding: str
    forceIPBinding: bool
    supportsIPv6: bool
    useSteamQueryForStatus: bool
    maxUsers: int
    environmentVariables: dict[str, str]


class TemplateMetadata(TypedDict):
    """A template's name, image and requirements, from :attr:`TemplateResponse.metadata`."""

    displayName: str
    "The game's name, or a translation key on the newer templates."
    description: str
    created: str
    updated: str
    os: int
    "eg. 3."
    aarchSupport: int
    author: str
    url: str
    displayImageSource: str
    """``"steam:<app id>"``, ``"url:<address>"`` or ``"internal:<name>"``."""
    endpointURIFormat: str
    configManifest: str
    metaConfigManifest: str
    configRoot: str
    specificDockerImage: str
    """eg. ``"cubecoders/ampbase:debian"``."""
    dockerRequired: bool
    dockerBaseReadOnly: bool
    containerPolicy: int
    containerPolicyReason: str
    extraSetupStepsURI: str
    prerequisites: list[str]
    """Packages the host must have.
    - AMP's templates leave it empty."""
    extraContainerPackages: list[str]
    """Packages AMP adds to the container image.
    - Most templates leave it empty, eg. ``"ark-sa"`` lists ``["pciutils"]``."""
    configReleaseState: int
    noCommercialUsage: bool
    eulaLocation: str
    configVersion: str
    releaseNotes: str
    breakingReleaseNotes: str
    deprecatedReason: str
    minAMPVersion: str
    minAgentVersion: Optional[str]
    appIsMultiIPAware: bool


class TemplatePort(TypedDict):
    """A port a game needs, from :attr:`TemplateResponse.portRequirements`."""

    name: str
    description: str
    ref: str
    """eg. ``"ServerPort"``; a shard's ports use the same names."""
    port: int
    "The default port."
    protocol: str
    """``"Both"``, ``"TCP"`` or ``"UDP"``."""
    offset: int
    range: int
    rangeSeparator: str
    required: bool
    childPorts: Optional[list[TemplatePort]]
    "Ports that follow this one, eg. a query port one above it."


class TemplatePortReferences(TypedDict):
    """Which of a template's ports does what, from :attr:`TemplateResponse.portReferences`.

    ``"0"`` means no port.
    """

    adminPortRef: str
    primaryApplicationPortRef: str
    universalSleepApplicationUDPPortRef: str
    universalSleepSteamQueryPortRef: str


class TemplateResponse(TypedDict):
    """One game template's whole definition, from ``GET /api/templates``."""

    id: str
    schemaVersion: int
    templateSlug: str
    """The template's name in every call, eg. ``"minecraft-java"``."""
    lifecycle: TemplateLifecycle
    management: TemplateManagement
    metadata: TemplateMetadata
    console: TemplateConsole
    portReferences: TemplatePortReferences
    updateStages: list[TemplateUpdateStage]
    "The steps an update runs, in order."
    preStartStages: list[TemplateUpdateStage]
    "The steps run before each start."
    portRequirements: list[TemplatePort]
    versionSources: list[TemplateVersionSource]
    settings: list[SettingSpec]
    configFileMappings: list[TemplateConfigFile]
    events: list[TemplateEvent]
    backupExclusions: list[str]
    """Paths a snapshot leaves out, eg. ``"logs/"``."""
    locale: dict[str, dict[str, str]]
    "A language to its translation keys and text. Often empty."
    steamLoginPlatforms: int
    """The systems whose first update needs a Steam login, as flags where 1 is Windows and 2 is Linux.
    - eg. 0 for no system, and 7 for the Call of Duty templates.
    - AMP works it out from the template's SteamCMD update steps, where anonymous login is off.
    - A shard on such a system needs a Steam credential, see :meth:`ShardModule.set_shard_credential`."""
    containerRuntimeAvailable: bool


class TemplateSourceResponse(TypedDict):
    """A git repository templates come from, from ``GET /api/templates/sources``."""

    id: str
    """eg. ``"official"`` or ``"amp3"``."""
    url: str
    isLocal: bool
    localDirectoryName: str
    isArchive: bool
    branch: str
    localPath: Optional[str]
    priority: int
    disabled: bool


class TemplateSyncResponse(TypedDict):
    """One source's sync, from ``POST /api/templates/sources/{id}/sync``."""

    sourceId: str
    headSha: str
    "The git commit the source is now at."
    changed: bool
    error: Optional[str]


class TemplateUpdateStage(TypedDict):
    """One step of an update or pre-start, from :attr:`TemplateResponse.updateStages`.

    The text fields a template leaves out are usually empty, but can be `None`, eg. on ``"duneawakening"``'s
    ``"Run schema migrations"`` step.
    """

    updateSource: int
    """What the step does, eg. 3 downloads a Steam app.
    - The numbers aren't named anywhere AMP shows."""
    updateStageName: str
    updateStageDescription: Optional[str]
    updateSourcePlatform: int
    updateSourceArch: int
    updateSourceData: str
    updateSourceArgs: str
    updateSourceVersion: Optional[str]
    updateSourceExtra: Optional[str]
    updateSourceTarget: Optional[str]
    updateSourceItems: str
    """The parts of the source to fetch, comma-separated, eg. ``"1064222,976738"``, empty to fetch all of it.
    - A SteamCMD step reads Steam depot IDs here and downloads only those depots.
    - The value can name a setting, eg. ``"{{IncludeCampaignFiles}}"``."""
    unzipUpdateSource: bool
    overwriteExistingFiles: bool
    forceDownloadPlatform: NotRequired[int]
    """Only on a few update steps: the system whose files a SteamCMD step downloads, eg. 1 (Windows) for a server run
    through Wine or Proton. Left out, it's the host's own."""
    updateSourceConditionSetting: Optional[str]
    updateSourceConditionValue: Optional[str]
    deleteAfterExtract: bool
    runInBackground: bool
    skipOnFailure: bool
    processToolOutput: bool
    oneShot: bool


class TemplateVersionSource(TypedDict):
    """Where a setting's candidate values come from, eg. Mojang's version list, from :attr:`TemplateResponse.versionSources`."""

    id: str
    """The :attr:`SettingSpec.valueSourceId` that uses it, eg. ``"mojang.versions"``."""
    url: str
    documents: list[dict[str, str]]
    format: int
    select: str
    value: str
    display: str
    fields: dict[str, str]
    where: dict[str, str]
    urlTemplate: str
    sort: int
    cacheMinutes: int
    dependsOn: list[str]
