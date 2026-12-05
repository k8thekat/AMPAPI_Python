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

from collections.abc import Mapping, Sequence
from typing import Any, Literal, NotRequired, Optional, TypedDict, Union

# Typed, as pyright stops inferring a tuple's items past 256 of them
__all__: tuple[str, ...] = (
    "AnalyticsAddressGroup",
    "AnalyticsAddressSearchResponse",
    "AnalyticsAddressSummary",
    "AnalyticsAddressUser",
    "AnalyticsAddressUsersResponse",
    "AnalyticsConnectedResponse",
    "AnalyticsConnectedUser",
    "AnalyticsCountryUsage",
    "AnalyticsForgetResponse",
    "AnalyticsGameUsage",
    "AnalyticsMinecraftProfile",
    "AnalyticsPeriod",
    "AnalyticsProfilesResponse",
    "AnalyticsRule",
    "AnalyticsServerInfo",
    "AnalyticsServerUsage",
    "AnalyticsSession",
    "AnalyticsSessionsResponse",
    "AnalyticsSteamBans",
    "AnalyticsSteamProfile",
    "AnalyticsTopUser",
    "AnalyticsTotals",
    "AnalyticsUserAddress",
    "AnalyticsUserAddressesResponse",
    "AnalyticsUserMatch",
    "AnalyticsUserSessionsResponse",
    "AnalyticsUsersResponse",
    "AnalyticsWindow",
    "AuditActionCount",
    "AuditEvent",
    "AuditFacetsResponse",
    "AuditOriginCount",
    "AuditPageResponse",
    "AuditRoot",
    "AuditRootsPageResponse",
    "AuditTreeNode",
    "AuditTreeResponse",
    "AuditUserCount",
    "BackupPlaceResponse",
    "BrandingResponse",
    "BusExpandResponse",
    "BusFirewallOutcome",
    "BusJoinInfo",
    "CapabilitiesResponse",
    "CodedErrorResponse",
    "ConsoleHistoryData",
    "ConsoleLineData",
    "CredentialKind",
    "CredentialRequest",
    "CredentialResponse",
    "CredentialVisibility",
    "DatastoreRequest",
    "DatastoreResponse",
    "DatastoreUsage",
    "DeletedShardPurgeResponse",
    "DeletedUserResponse",
    "DiagnosticsResponse",
    "DownloadTicketResponse",
    "ExpiredPasswordRequest",
    "FileACLChange",
    "FilePrincipal",
    "FileVerb",
    "FirewallGatewayRoute",
    "FirewallGatewayRouteKey",
    "FirewallPrivateNetworkStatus",
    "FirewallRejectedGatewayRoute",
    "FirewallRejectedInterface",
    "FirewallRejectedPeer",
    "FirewallRejectedPrivateNetworkEntry",
    "FirewallRejectedRule",
    "FirewallResponse",
    "FirewallRule",
    "FirewallStatus",
    "FirewallWireGuardInterface",
    "FirewallWireGuardInterfaceStatus",
    "FirewallWireGuardPeer",
    "FirewallWithheldRule",
    "GatewayConflict",
    "GatewayEgressRequest",
    "GatewayEligibilityResponse",
    "GatewayPreflightResponse",
    "GatewayRequest",
    "GatewayResponse",
    "GatewayStatus",
    "HTTPSCheck",
    "HTTPSCheckResponse",
    "HTTPSSetupStatusResponse",
    "HTTPSStateResponse",
    "HealthStatusResponse",
    "HiddenDeletedShards",
    "HubTokenResponse",
    "InviteAcceptRequest",
    "InviteAcceptedResponse",
    "InvitePreviewResponse",
    "InviteRequest",
    "InviteResponse",
    "InviteTokenResponse",
    "LicenceAgreementResponse",
    "LicenceQueryResponse",
    "LicenceResponse",
    "LicenceStatusResponse",
    "LicenceTermsAcceptance",
    "LicenceTermsRequest",
    "LifecycleEventData",
    "LoginRequest",
    "LoginResponse",
    "MessageBusService",
    "MessageBusStatsResponse",
    "MessageErrorResponse",
    "MonitoringThresholdsResponse",
    "NetworkAdvisory",
    "NetworkProbe",
    "NetworkStatusData",
    "PanelUpdateResponse",
    "PasskeyFlowResponse",
    "PasskeyLoginRequest",
    "PasskeyRegisterRequest",
    "PasskeyRegisteredResponse",
    "PasskeyRequiredResponse",
    "PasskeyResponse",
    "PasswordChangeRequest",
    "PasswordChangeRequiredResponse",
    "PasswordPolicyResponse",
    "PermissionNode",
    "PermissionsResponse",
    "PlatformWarningResponse",
    "PortClaimFreePorts",
    "PortClaimResponse",
    "PortClaimsResponse",
    "PortProtocol",
    "PreferencesData",
    "PreviewStatus",
    "PreviewUpdate",
    "Principal",
    "PrivateNetworkMember",
    "PrivateNetworkPath",
    "PrivateNetworkResponse",
    "PrivateNetworkSpireStatus",
    "ProblemDetailsResponse",
    "ProfileRequest",
    "ProfileResponse",
    "ProfileSessionResponse",
    "PublicationRequest",
    "PublicationResponse",
    "PublicationStatus",
    "PublicationUpdateRequest",
    "QueryParameters",
    "ReasonErrorResponse",
    "RecoveryCodesResponse",
    "RecoveryCodesStatusResponse",
    "RevokedSessionsResponse",
    "RoleRequest",
    "RoleResponse",
    "RoleUpdateRequest",
    "RunningSubTaskData",
    "RunningTaskData",
    "SSHKeyRequest",
    "SSHKeyResponse",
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
    "SecondFactorRequest",
    "SettingAction",
    "SettingActionResponse",
    "SettingCandidate",
    "SettingSpec",
    "SettingValues",
    "SettingsManifestResponse",
    "SettingsSaveResponse",
    "SetupAdminRequest",
    "SetupNetworkResponse",
    "SetupProvisionStatusResponse",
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
    "SpireCPU",
    "SpireEnrollmentAdmission",
    "SpireEnrollmentCreatedResponse",
    "SpireEnrollmentHostResponse",
    "SpireEnrollmentRequest",
    "SpireEnrollmentResponse",
    "SpireEnrollmentRevokeRequest",
    "SpireIPAddress",
    "SpireIPOptionResponse",
    "SpireImportBlockedItem",
    "SpireImportDiscoveredPort",
    "SpireImportEvidence",
    "SpireImportItem",
    "SpireImportMatch",
    "SpireImportPreflightResponse",
    "SpireImportReadyItem",
    "SpireImportRecovery",
    "SpireImportRequest",
    "SpireImportResponse",
    "SpireImportScanRequest",
    "SpireImportScanResponse",
    "SpireImportScanServer",
    "SpireImportSize",
    "SpireImportUnreadable",
    "SpireJavaRuntime",
    "SpirePlatform",
    "SpirePortResponse",
    "SpirePresenceData",
    "SpireResponse",
    "SpireStartupEntry",
    "SpireStartupResponse",
    "SpireStatusData",
    "SpireStorageResponse",
    "SpireUsageIntervalResponse",
    "SpireUsageResponse",
    "SystemBusResponse",
    "TaskResponse",
    "TaskStep",
    "TaskStepProgress",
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
    "TokenClaims",
    "TokenResponse",
    "TunnelEnd",
    "TunnelFrontHost",
    "TunnelFrontResponse",
    "TunnelResponse",
    "TunnelStatus",
    "UpdateRolledBack",
    "UpdateSpireBehind",
    "UpdateStatusResponse",
    "UpdateSystemAgentHold",
    "UserCreateRequest",
    "UserResponse",
    "UserUpdateRequest",
    "ValidationErrorResponse",
    "WrappedID",
)


# TODO: Check against a live capture; typed from AMP's OpenAPI `AddressGroup` alone (#3-56.3af).
# Every address search so far found no address, and as of AMP 3.0.1 a range search is answered 500.
class AnalyticsAddressGroup(TypedDict):
    """One address an address search found and the players seen at it, from :attr:`AnalyticsAddressSearchResponse.addresses`."""

    address: str
    network: str
    kind: str
    """``"Public"``, ``"Tunnel"``, ``"Shared"`` (carrier-grade NAT), ``"Private"`` or ``"Loopback"``."""
    recovered: bool
    "If AMP followed every session at the address back through its own relays or not."
    users: list[AnalyticsAddressUser]


class AnalyticsAddressSearchResponse(TypedDict):
    """``GET /api/analytics/addresses``, the addresses matching one address searched for, and their players."""

    range: str
    "What AMP searched, eg. the address as given."
    kind: str
    """``"Public"``, ``"Tunnel"``, ``"Shared"`` (carrier-grade NAT), ``"Private"`` or ``"Loopback"``."""
    users: int
    "How many players were seen across every address found."
    serverInfo: dict[str, AnalyticsServerInfo]
    "A shard ID to the shard's name and game."
    isDemo: bool
    addresses: list[AnalyticsAddressGroup]
    "The addresses found, the most recently used address first."


class AnalyticsAddressSummary(TypedDict):
    """An address searched for, from :attr:`AnalyticsUsersResponse.address`."""

    range: str
    kind: str
    """``"Public"``, ``"Tunnel"``, ``"Shared"`` (carrier-grade NAT), ``"Private"`` or ``"Loopback"``."""
    addresses: int
    users: int


# TODO: Check against a live capture; typed from AMP's OpenAPI `AddressUser` alone (#3-56.3af).
# Every address read so far listed no players.
class AnalyticsAddressUser(TypedDict):
    """One player seen at an address, from :attr:`AnalyticsAddressUsersResponse.users` and :attr:`AnalyticsAddressGroup.users`."""

    userKey: str
    "The key the other analytics calls take."
    displayName: Optional[str]
    "`None` unless the logged in user may see names on the player's shards."
    firstSeen: str
    lastSeen: str
    sessions: int
    shards: list[str]
    "The shard IDs the player was seen on from the address."


class AnalyticsAddressUsersResponse(TypedDict):
    """``GET /api/analytics/addresses/users``, the players seen at one address."""

    address: str
    network: str
    "What AMP matched on: the address itself, or an IPv6 address's /64 network."
    kind: str
    """``"Public"``, ``"Tunnel"``, ``"Shared"`` (carrier-grade NAT), ``"Private"`` or ``"Loopback"``."""
    users: list[AnalyticsAddressUser]
    "The players, the most recently seen player first."
    serverInfo: dict[str, AnalyticsServerInfo]
    "A shard ID to the shard's name and game."
    isDemo: bool


class AnalyticsConnectedResponse(TypedDict):
    """``GET /api/analytics/connected/{shard_id}``, what a shard knows about one player connected to it now."""

    user: AnalyticsConnectedUser
    # TODO: Recheck `minecraft` and `steam` with a real player, as AMP's OpenAPI `ConnectedProfile` doesn't list them (#3-65).
    # As of AMP 3.0.2 AMP still sends both in the analytics profiles reply, so we keep them here too.
    minecraft: Optional[AnalyticsMinecraftProfile]
    "`None` for a player who isn't on Minecraft."
    profileState: str
    """How far the profile lookups got, as :attr:`AnalyticsProfilesResponse.state`, or ``"none"`` for a player with no ID
    AMP can look up."""
    analyticsKey: Optional[str]
    "`None` unless analytics has seen the player and the logged in user may see who the shard's players are."
    userKey: Optional[str]
    "The key the other analytics calls take, `None` unless the logged in user may see addresses."
    addressKind: Optional[str]
    """``"Public"``, ``"Tunnel"``, ``"Shared"`` (carrier-grade NAT), ``"Private"`` or ``"Loopback"``. `None` when AMP
    doesn't know the address, or the logged in user may not see addresses."""
    # TODO: Check these three against a live capture; typed from AMP's OpenAPI `ConnectedProfile` alone (#3-56.3af).
    # A Minecraft player alone at a LAN address left them `None`.
    steam: Optional[AnalyticsSteamProfile]
    "The player's Steam profile, `None` unless the player has a Steam ID that AMP could look up."
    othersAtAddress: Optional[int]
    """How many other players connected from the player's address. `None` unless the logged in user holds
    `analytics.addresses` on the shard and the address is a kind where the count means something."""
    recoveredAddress: Optional[str]
    "The address the player really connected from, when the shard saw a relay's address and AMP followed the relay back."


class AnalyticsConnectedUser(TypedDict):
    """The player in :attr:`AnalyticsConnectedResponse.user`, as the shard lists them (see :class:`ShardPlayer`)."""

    name: str
    id: str
    sessionId: str
    endpoint: Optional[str]
    "The address and port the player connected from, `None` when the app doesn't report an address."
    joinedAt: str
    idKind: str
    """eg. ``"minecraft-uuid"``."""


class AnalyticsCountryUsage(TypedDict):
    """One country the players came from, from :attr:`AnalyticsSessionsResponse.countries`."""

    country: str
    """A lower-case ISO 3166-1 alpha-2 code, eg. ``"us"``. A player on a LAN address was counted as ``"xx"``."""
    sessions: int
    sessionsPercent: float
    minutes: float
    minutesPercent: float
    users: Optional[int]
    "How many players the country sent, `None` when AMP answered from its precomputed totals."


class AnalyticsForgetResponse(TypedDict):
    """``DELETE /api/analytics/sessions/users/{key}``, what was erased about one player."""

    records: int
    days: int


class AnalyticsGameUsage(TypedDict):
    """One game the players played, across every shard running the game, from :attr:`AnalyticsSessionsResponse.games`."""

    game: str
    """The template slug, eg. ``"minecraft-java"``."""
    sessions: int
    sessionsPercent: float
    minutes: float
    minutesPercent: float
    users: int
    "How many players, counting a player on two shards of the game once."
    servers: int
    "How many of the game's shards had a player on them."


class AnalyticsMinecraftProfile(TypedDict):
    """A player's Minecraft profile, from :attr:`AnalyticsProfilesResponse.minecraft` and :class:`AnalyticsConnectedResponse`."""

    uuid: str
    name: str
    skinHash: Optional[str]
    "What :meth:`AnalyticsModule.get_analytics_skin` takes, `None` for a default skin."
    slim: bool
    "If the skin uses the slim arms model or not."
    hasCape: bool


class AnalyticsPeriod(TypedDict):
    """A stretch of time and the players in it, from :class:`AnalyticsSessionsResponse`."""

    start: str
    end: str
    users: int


class AnalyticsProfilesResponse(TypedDict):
    """``GET /api/analytics/profiles``, players' Steam and Minecraft profiles, keyed by the player's key.

    A shard only keeps profiles with its `userSpecificData` setting on.
    """

    # TODO: Check against a live capture; typed from AMP's OpenAPI `ProfilesAnswer` and `SteamProfile` alone (#3-56.3af).
    # Only a Minecraft player has been seen, so every capture has `steam` empty.
    # TODO: Recheck `steam` and `minecraft` with a real player, as AMP's OpenAPI `ProfilesAnswer` doesn't list them (#3-65).
    # As of AMP 3.0.2 AMP still sends both, empty for the demo players, so we keep them.
    steam: dict[str, AnalyticsSteamProfile]
    minecraft: dict[str, AnalyticsMinecraftProfile]
    state: str
    """How far the profile lookups got.

    - ``"complete"``.
    - ``"pending"``: some players are still to be looked up, a few at a time.
    - ``"keyRejected"``: Steam refused the Web API key, so AMP read the slower community profile instead.
    - ``"unreachable"``.
    - ``"off"``: the lookups are turned off in the settings.
    - ``"notLicensed"``: the licence doesn't include profiles, which need AMP Professional Edition or above.
    """
    isDemo: bool


class AnalyticsRule(TypedDict):
    """How many visits in how many days make a player active, from the analytics settings."""

    visits: int
    days: int


class AnalyticsServerInfo(TypedDict):
    """A shard's name and game, from an analytics reply's `serverInfo`."""

    name: str
    game: str
    """The template slug, eg. ``"teeworlds"``."""
    gameName: str
    image: str
    """eg. ``"steam:380840"``."""


class AnalyticsServerUsage(TypedDict):
    """How busy one shard was, from :attr:`AnalyticsSessionsResponse.servers` and :attr:`AnalyticsUserSessionsResponse.servers`."""

    shardId: str
    sessions: int
    sessionsPercent: float
    minutes: float
    minutesPercent: float
    users: int
    "How many players were on the shard."


class AnalyticsSession(TypedDict):
    """One player's time on one shard, from :attr:`AnalyticsUserSessionsResponse.sessions`."""

    sessionRef: str
    shardId: str
    userKey: str
    idKind: str
    """What the player's ID is, eg. ``"minecraft-uuid"``."""
    country: str
    """A lower-case ISO 3166-1 alpha-2 code, eg. ``"us"``. A player on a LAN address was counted as ``"xx"``."""
    startedAt: str
    endedAt: str
    running: bool
    "If the session was still open when AMP read the records or not."
    displayName: Optional[str]
    "`None` when the shard stores no user-specific data."


class AnalyticsSessionsResponse(TypedDict):
    """``GET /api/analytics/sessions``, the player summary for the analytics page."""

    window: AnalyticsWindow
    "The span the numbers cover, the last 30 days unless asked."
    current: AnalyticsTotals
    previous: AnalyticsTotals
    change: dict[str, Optional[float]]
    "The :class:`AnalyticsTotals` keys, each the percentage change, `None` where the previous window had nothing to compare."
    activity: list[AnalyticsPeriod]
    "One a day."
    countries: list[AnalyticsCountryUsage]
    topUsers: list[AnalyticsTopUser]
    busiest: AnalyticsPeriod
    quietest: AnalyticsPeriod
    servers: list[AnalyticsServerUsage]
    "The busiest shard first."
    games: list[AnalyticsGameUsage]
    "The busiest game first."
    isDemo: bool
    """`True` when the numbers are made up: the licence doesn't include analytics, or a debug build of AMP was asked
    for its demo data."""
    serverInfo: dict[str, AnalyticsServerInfo]
    "A shard ID to the shard's name and game."
    rule: AnalyticsRule


# TODO: Check against a live capture; typed from AMP's OpenAPI `SteamBans` alone (#3-56.3af).
# No Steam player has been seen.
class AnalyticsSteamBans(TypedDict):
    """What Steam says about a player's bans, from :attr:`AnalyticsSteamProfile.bans`. Bans are public on a private profile too."""

    vacBanned: bool
    vacBans: Optional[int]
    "How many VAC bans, `None` when AMP read the community profile, which only says if there's a ban."
    gameBans: Optional[int]
    "How many bans the games' own developers gave, `None` when not known."
    daysSinceLastBan: Optional[int]
    "`None` when not known, or when there's no ban."
    communityBanned: Optional[bool]
    "`None` when not known."
    tradeBanned: bool
    any: bool
    "If there's a ban of any kind on record or not."


# TODO: Check against a live capture; typed from AMP's OpenAPI `SteamProfile` alone (#3-56.3af).
# No Steam player has been seen.
class AnalyticsSteamProfile(TypedDict):
    """A player's Steam profile, from :attr:`AnalyticsProfilesResponse.steam` and :attr:`AnalyticsConnectedResponse.steam`."""

    steamId: str
    "The Steam64 ID."
    personaName: Optional[str]
    "The name the player goes by on Steam now."
    avatarHash: Optional[str]
    "What :meth:`AnalyticsModule.get_analytics_avatar` takes, `None` for Steam's default avatar."
    visibility: str
    """Who may see the profile's details, one of ``"Unknown"``, ``"Private"``, ``"FriendsOnly"`` or ``"Public"``."""
    createdAt: Optional[str]
    "When the Steam account was made, `None` unless the profile is public."
    countryCode: Optional[str]
    "The lower-case ISO 3166-1 code on the profile, `None` unless the profile is public and has a country set."
    bans: Optional[AnalyticsSteamBans]
    "`None` when Steam didn't answer."
    limited: Optional[bool]
    """If the account never spent money on Steam or not. Only the community profile says, so a profile read from the
    Steam Web API holds `None`."""
    source: str
    "Where AMP read the profile from, the Steam Web API or the community profile page."
    profileUrl: Optional[str]
    "The profile page by Steam64 ID, so the link survives a rename."


class AnalyticsTopUser(TypedDict):
    """A player who spent the most time on the shards, from :attr:`AnalyticsSessionsResponse.topUsers`."""

    userKey: str
    "The key the other analytics calls take."
    displayName: Optional[str]
    "`None` when the shard stores no user-specific data."
    sessions: int
    minutes: float
    percent: float
    servers: int
    """How many shards the time was spent on. AMP only counts several shards for an ID that names the same player
    on every shard, eg. a Steam ID. A player's name is only matched within a single shard."""
    online: bool
    "If the player is connected right now or not."


class AnalyticsTotals(TypedDict):
    """Player totals from :class:`AnalyticsSessionsResponse` and :class:`AnalyticsUserSessionsResponse`."""

    sessions: int
    uniqueUsers: int
    newUsers: int
    minutes: float
    bounceRatePercent: float
    averageSessionMinutes: float
    sessionsPerUser: float
    longestSessionMinutes: float
    activeUsers: int
    activeRatePercent: float


class AnalyticsUserAddress(TypedDict):
    """One address a player was seen at, from :attr:`AnalyticsUserAddressesResponse.addresses`."""

    address: str
    network: str
    token: str
    kind: str
    """eg. ``"Private"`` or ``"Public"``."""
    country: str
    firstSeen: str
    lastSeen: str
    sessions: int
    shards: list[str]
    "The shard IDs the player was seen on from it."
    recovered: bool
    # TODO: Check against a live capture; typed from AMP's OpenAPI `AddressUse` alone (#3-56.3af).
    # A player alone at an address left it `None`.
    otherUsers: Optional[int]
    """How many other players the logged in user can see connected from the address, `None` where AMP doesn't match
    players by the address."""


class AnalyticsUserAddressesResponse(TypedDict):
    """``GET /api/analytics/users/{key}/addresses``, the addresses one player was seen at.

    A shard only keeps addresses with its `userSpecificData` setting on.
    """

    addresses: list[AnalyticsUserAddress]
    serverInfo: dict[str, AnalyticsServerInfo]
    isDemo: bool


class AnalyticsUserSessionsResponse(TypedDict):
    """``GET /api/analytics/sessions/users/{key}``, one player's history.

    An unknown player answers 200 with everything empty.
    """

    userKey: str
    displayName: Optional[str]
    totals: AnalyticsTotals
    servers: list[AnalyticsServerUsage]
    "The shards the player spent the window on, the busiest shard first."
    sessions: list[AnalyticsSession]
    "The player's sessions in the window, the newest session first."
    firstSeen: Optional[str]
    lastSeen: Optional[str]
    isActive: bool
    recentVisits: int
    rule: AnalyticsRule
    serverInfo: dict[str, AnalyticsServerInfo]
    isDemo: bool
    """`True` for a made-up player from a debug build of AMP's demo data."""


class AnalyticsUserMatch(TypedDict):
    """A player a search found, from :attr:`AnalyticsUsersResponse.users`."""

    userKey: str
    "The key the other analytics calls take."
    displayName: Optional[str]
    "`None` when the shard stores no user-specific data."
    userId: Optional[str]
    idKind: str
    """What the player's ID is, eg. ``"minecraft-uuid"``."""
    shards: list[str]
    "The shard IDs the player was seen on."
    lastSeen: str


class AnalyticsUsersResponse(TypedDict):
    """``GET /api/analytics/users``, a player search."""

    users: list[AnalyticsUserMatch]
    serverInfo: dict[str, AnalyticsServerInfo]
    isDemo: bool
    address: Optional[AnalyticsAddressSummary]
    "A summary of the address when the search text is an address, else `None`."


# The span of `AnalyticsSessionsResponse.window`, in the functional form as its `from` key is a Python keyword.
# Both ends are ISO 8601 in UTC, eg. "2026-10-11T00:07:52.6209832+00:00".
AnalyticsWindow = TypedDict(
    "AnalyticsWindow",
    {
        "from": str,
        "to": str,
    },
)


class AuditActionCount(TypedDict):
    """One action and how often it was logged, from :attr:`AuditFacetsResponse.actions`."""

    action: str
    count: int


class AuditEvent(TypedDict):
    """One audit log entry, from :attr:`AuditPageResponse.items`."""

    id: str
    tenantId: str
    timestamp: str
    severity: int
    """An :class:`AuditSeverity` number: 0 ``"Info"``, 1 ``"Warning"`` or 2 ``"Security"``, the names the `min_severity` filter
    takes."""
    principal: Principal
    "Who or what did it."
    action: str
    """eg. ``"ShardCreated"`` or ``"SharedCredentialDeleted"``."""
    targetType: str
    """eg. ``"Shard"``, ``"User"`` or ``"Setting"``."""
    targetId: str
    taskId: Optional[str]
    correlationId: Optional[WrappedID]
    """Shared by every event in one flow. :meth:`AuditModule.get_audit_tree` takes the event's `correlationId["value"]`.
    `None` only for an event written before AMP kept flows."""
    actionId: Optional[WrappedID]
    "`None` only for an event written before AMP kept actions."
    causationActionId: Optional[WrappedID]
    "The action that led to this event's action, `None` for the event that started the flow."
    origin: int
    """An :class:`AuditOrigin` number: 0 ``"System"``, 1 ``"User"``, 2 ``"UserFlow"``, 3 ``"Scheduled"`` or 4
    ``"Impersonation"``, the names the `origin` filter takes."""
    rootPrincipal: Optional[Principal]
    "Who started the flow. `None` only for an event written before AMP kept flows, where `principal` stands in."
    details: Optional[str]
    "More about the event, as JSON in a string."
    originIp: Optional[str]
    "The address of the request behind the event, `None` for an event AMP raised by itself."
    originSpireId: Optional[str]
    "The spire that raised the event, `None` only for an event written before AMP kept the spire."
    originNode: str
    "The spire's host name."


class AuditFacetsResponse(TypedDict):
    """``GET /api/audit/facets``, what the audit log's filters can choose from."""

    actions: list[AuditActionCount]
    users: list[AuditUserCount]
    targetTypes: list[str]
    origins: list[AuditOriginCount]


class AuditOriginCount(TypedDict):
    """One origin and how often it was logged, from :attr:`AuditFacetsResponse.origins`."""

    origin: int
    """An :class:`AuditOrigin` number, eg. 1 for ``"User"``."""
    count: int


class AuditPageResponse(TypedDict):
    """``GET /api/audit``, one page of the audit log, newest first unless asked."""

    total: int
    "How many events match, over every page."
    page: int
    pageSize: int
    "50 unless asked; AMP caps it at 200."
    caughtUp: bool
    "`False` while AMP is still loading the audit log into its index, so the page may be missing events."
    items: list[AuditEvent]


class AuditRoot(TypedDict):
    """One flow of events, from :attr:`AuditRootsPageResponse.items`."""

    correlationId: str
    "The ID :meth:`AuditModule.get_audit_tree` takes."
    root: AuditEvent
    "The event that started the flow."
    eventCount: int
    startedAt: str
    endedAt: str
    maxSeverity: int
    "The highest :class:`AuditSeverity` number of any event in the flow."
    rootMissing: bool
    """`True` when AMP's index no longer holds the flow's first events, so the earliest event it holds is `root`."""


class AuditRootsPageResponse(TypedDict):
    """``GET /api/audit/roots``, one page of the audit log grouped into flows."""

    total: int
    page: int
    pageSize: int
    caughtUp: bool
    "`False` while AMP is still loading the audit log into its index, so the page may be missing flows."
    items: list[AuditRoot]


class AuditTreeNode(TypedDict):
    """One event in a flow and the events it led to, from :attr:`AuditTreeResponse.root`."""

    event: AuditEvent
    children: list[AuditTreeNode]


class AuditTreeResponse(TypedDict):
    """``GET /api/audit/tree/{correlation_id}``, every event in one flow."""

    correlationId: str
    rootMissing: bool
    """`True` when AMP's index no longer holds the flow's first events, so the tree starts at the earliest event it
    holds."""
    eventCount: int
    startedAt: str
    endedAt: str
    root: AuditTreeNode


class AuditUserCount(TypedDict):
    """One user and how many events they caused, from :attr:`AuditFacetsResponse.users`."""

    userId: str
    name: str
    count: int


class BackupPlaceResponse(TypedDict):
    """The datastore a spire stores new backups on, from ``GET /api/spires/{id}/backup-place``.

    :meth:`SpireModule.set_spire_backup_place` answers with the datastore as AMP saved it.
    """

    datastoreId: Optional[str]
    """The datastore that holds new backups, `None` to store each shard's backups on the shard's own datastore."""


class BrandingResponse(TypedDict):
    """``GET /api/branding``, the names and logo the login page shows."""

    productName: str
    "Empty for AMP's own."
    loginHeading: str
    """The login page's heading.
    - Empty when the login page shows the web panel's default heading.
    - The default heading is in the visitor's language."""
    loginWelcomeText: str
    logoUrl: str
    defaultTheme: str
    """eg. ``"proteus"``, lower case where the settings say ``"Proteus"``."""


class BusExpandResponse(TypedDict):
    """``POST /api/system/bus/expand``, the message bus once it's open to other machines."""

    joinInfo: BusJoinInfo
    "How to reach the bus now, as :attr:`SystemBusResponse.joinInfo` reads from then on."
    firewall: BusFirewallOutcome


class BusFirewallOutcome(TypedDict):
    """The port AMP opened on the host for the message bus, from :attr:`BusExpandResponse.firewall`."""

    outcome: str
    """``"Open"``, ``"NotManaged"``, ``"Pending"`` or ``"WriteFailed"``."""
    port: int
    "eg. 4222."
    generation: Optional[int]
    """The firewall state that opens the port, `None` unless `outcome` is ``"Open"``."""
    agentRunning: bool
    """If AMP's system agent, which opens the port, was running.
    - Without the agent, the port has to be opened by hand."""


class BusJoinInfo(TypedDict):
    """What another machine needs to reach the message bus, from :attr:`SystemBusResponse.joinInfo`."""

    servers: list[str]
    """eg. ``["tls://127.0.0.1:4222"]``, then the machine's own network address once the bus is open to other machines."""
    prefix: str
    hostCandidates: list[str]
    caCert: str
    joinBlob: str
    """An empty string, even with the bus open.
    - A join file for a new machine comes from :meth:`EnrollmentModule.create_spire_enrollment`."""


class CapabilitiesResponse(TypedDict):
    """``GET /api/auth/capabilities``, which needs no session."""

    passkeysAvailable: bool
    """If passkeys work for this request.
    - The value depends on the address the request came in on."""
    passkeyStatus: str
    """eg. ``"NotConfigured"`` (no public address set), ``"OriginMismatch"`` (not asked at that address),
    ``"IpAddressHost"`` (the public address is an IP address) or ``"Eligible"``."""
    passkeyMessageKey: str
    """A translation key for the status's message, eg. ``"passkeys.origin.notConfigured"``."""
    rpId: Optional[str]
    "The WebAuthn relying party ID, the public address's host name, `None` until a public address is set."
    expectedOrigin: Optional[str]
    passkeyPolicy: str
    """``"Optional"``, ``"Encouraged"`` or ``"Required"``."""


class CodedErrorResponse(TypedDict):
    """An error AMP builds itself, AMP's `ApiError`.

    - The body of a refusal, eg. a wrong `reauth` password or a missing setup code.
    - A field in a reply, eg. :attr:`SnapshotData.failure`.
    - The raw form of a :class:`CodedError`, eg. :attr:`Snapshot.failure`.
    """

    code: str
    "A dotted translation key, eg. ``auth.error.reproofRejected``."
    params: Optional[dict[str, Any]]
    """Values for the `code` translation, eg. ``{"scope": "shard"}``. Often `None`."""
    message: str
    "The English text of `code`."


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


class CredentialRequest(TypedDict):
    """The body of ``POST /api/credentials``."""

    kind: CredentialKind
    title: str
    username: str
    secret: str
    visibility: NotRequired[CredentialVisibility]


class CredentialResponse(TypedDict):
    """One stored secret shards can use, from ``GET /api/credentials``.

    AMP never sends the secret back.
    """

    id: str
    title: str
    kind: str
    """One of ``"SteamCmd"``, ``"Smtp"``, ``"DiscordWebhook"`` or ``"ApiKey"``."""
    visibility: str
    """``"Private"`` or ``"Public"``."""
    mine: bool
    "If the logged in user made it."
    username: Optional[str]
    "`None` unless the logged in user made the credential."
    shardCount: Optional[int]
    """How many shards use the credential.
    - `None` unless the logged in user made the credential or holds ``credentials.manage``."""
    createdAt: str
    updatedAt: str


class DatastoreRequest(TypedDict):
    """The body of ``POST /api/spires/{id}/datastores``, which makes a datastore, or with `id` replaces that datastore whole."""

    id: NotRequired[str]
    "The datastore to replace. AMP makes a new datastore with this ID when the spire has no datastore by that ID."
    name: str
    path: str
    isDefault: bool
    enabled: bool
    softLimitMb: int
    tags: list[str]


class DatastoreResponse(TypedDict):
    """One of a spire's datastores, the folders shards are kept in, from ``GET /api/spires/{id}/datastores``."""

    id: str
    name: str
    path: str
    """eg. ``"/opt/cubecoders/amp3/data/Datastores/Default"``. AMP doesn't check the folder exists."""
    isDefault: bool
    enabled: bool
    "If new shards can be put here or not."
    softLimitMb: int
    """0 for no limit. Once the scanned use reaches it, AMP refuses new shards here (the import preflight's
    `batchBlock` 3); the shards already here keep running and can still grow."""
    tags: list[str]
    """The user's own labels, eg. ``["scratch"]``, and the storage medium where AMP detected it (``"NVMe"``, ``"SSD"``
    or ``"HDD"``), as on a spire's ``"Default"`` datastore."""


class DatastoreUsage(TypedDict):
    """One datastore's disk use, from :attr:`SpireUsageResponse.datastores`."""

    datastoreId: str
    totalUsedMb: int
    driveFreeMb: int
    driveTotalMb: int
    shards: list[ShardUsage]
    # TODO: Check against a live capture; typed from AMP 3.0.2's OpenAPI `DatastoreUsage` alone (#3-65).
    # Every capture has it `None`: no system agent has refused a datastore on the test VMs.
    agentRefusal: Optional[str]
    """Why the spire's system agent refuses the datastore, as a code, `None` while the agent doesn't refuse it."""


class DeletedShardPurgeResponse(TypedDict):
    """A purge of deleted shards, from ``POST /api/spires/{id}/purge-expired-shards`` and ``.../purge-deleted-shards``."""

    purging: int
    "How many shards the spire started purging, 0 when there's no shard to purge."


class DeletedUserResponse(TypedDict):
    """``DELETE /api/users/{id}``, which answers 200 with a body where other deletes answer 204."""

    # TODO: Check against a live capture; typed from AMP's OpenAPI `UserDeletedDto` and `ApiError` alone (#3-56.3ab).
    # Every delete so far had no warnings; a warning needs a cleanup step to fail.
    warnings: list[CodedErrorResponse]
    "The parts of the user's data AMP couldn't remove. The user is deleted either way."


class DiagnosticsResponse(TypedDict):
    """``GET /api/support/diagnostics``, the details a support request asks for."""

    ampVersion: str
    codename: str
    buildCommit: str
    configuration: str
    """eg. ``"Production"``."""
    operatingSystem: str
    architecture: str
    hardwarePlatform: str
    cpuModel: str
    cpuTopology: str
    """Sockets, cores and threads, eg. ``"2S/1C/1T"``."""
    hostname: str
    totalRamMb: int
    virtualization: str
    """eg. ``"QEMU_KVM"``."""
    natsStatus: str
    """The message bus, ``"Connected"`` or ``"Disconnected"``."""
    # TODO: Drop the field doc once AMP reports its uptime (U11).
    # As of AMP 3.0.1 it counts from about the first diagnostics request, on a panel up for days.
    uptimeSeconds: int
    """Not the panel's uptime: it counts up, but not from when the panel started."""
    auditOrphanWrites: int
    auditRelaunchCarriedWrites: int
    ipv6: str
    """``"Unknown"``, ``"Unavailable"``, ``"Working"`` or ``"BlackHoled"``, with the reason in `ipv6Detail`."""
    ipv6Detail: str
    containerRuntime: str
    """``"Podman"`` or ``"Docker"``, empty when neither answered."""
    containerRuntimeVersion: str
    containerRuntimeVerdict: str
    """``"Unknown"`` before the first check, then ``"NotFound"``, ``"Usable"`` or ``"Unusable"``."""
    # TODO: Check against a live capture; typed from AMP's OpenAPI `DiagnosticsDto` alone (#3-56.2h).
    # Every capture has it `None`, with the runtime usable.
    containerRuntimeReason: Optional[CodedErrorResponse]
    "The coded reason behind `containerRuntimeVerdict`, when AMP gives a reason."


class DownloadTicketResponse(TypedDict):
    """A download ticket, from ``POST /api/shards/{id}/files/download-ticket`` and the other ``download-ticket`` routes."""

    ticket: str
    """Sent as the download's `ticket` query parameter. AMP takes a ticket once, from the session that asked for it."""
    expiresAt: str
    """When AMP stops taking the ticket, 60 seconds after it was made."""


class ExpiredPasswordRequest(TypedDict):
    """The body of ``POST /api/auth/change-expired-password``."""

    username: str
    currentPassword: str
    newPassword: str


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


class FirewallGatewayRoute(TypedDict):
    """A gateway's port AMP's system agent forwards on the front spire, from :attr:`FirewallStatus.gatewayApplied`."""

    interfaceName: str
    """The WireGuard tunnel it goes over, eg. ``"amp-7f7e2fff"``."""
    publicPort: int
    protocol: str
    """``"Tcp"`` or ``"Udp"``."""
    targetIp: str
    "The shard's address on the tunnel, its gateway's :attr:`GatewayStatus.address`."
    targetPort: int
    key: FirewallGatewayRouteKey


class FirewallGatewayRouteKey(TypedDict):
    """The protocol and port that tell gateway routes apart on the front spire, from :attr:`FirewallGatewayRoute.key`."""

    protocol: str
    """``"Tcp"`` or ``"Udp"``."""
    publicPort: int


class FirewallPrivateNetworkStatus(TypedDict):
    """The private networks as AMP's system agent last applied them on this spire, from :attr:`FirewallStatus.privateNetworks`.

    See :meth:`NetworkModule.create_private_network`.
    """

    hubPublicKey: str
    "The WireGuard public key of this spire's private network hub."
    hubListenPort: int
    """The UDP port the hub listens on, eg. 41821.
    - :meth:`SpireModule.get_spire_port_claims` lists the port with the `service` ``"PrivateNetworkHub"``."""
    membersApplied: int
    "How many of this spire's member shards the agent has put on their networks."
    hubPeersApplied: list[str]
    "The WireGuard public keys of the hub's peers, eg. the other spire's hub in a network across two spires."
    routesApplied: int
    routedAddresses: list[str]
    """The member addresses on other spires this spire routes to, eg. ``["10.84.0.2"]``."""
    nativeMembersApplied: list[str]
    rejected: list[FirewallRejectedPrivateNetworkEntry]


# TODO: Check against a live capture; typed from AMP's OpenAPI `RejectedGatewayRoute` alone (#3-56.2ap).
# Every capture has `gatewayRejected` empty.
class FirewallRejectedGatewayRoute(TypedDict):
    """A gateway route AMP's system agent couldn't apply, from :attr:`FirewallStatus.gatewayRejected`."""

    route: FirewallGatewayRoute
    reason: str


class FirewallRejectedInterface(TypedDict):
    """A WireGuard tunnel AMP's system agent couldn't bring up, from :attr:`FirewallStatus.wireGuardRejected`."""

    interface: FirewallWireGuardInterface
    reason: str
    """eg. ``"The file does not exist."`` while a new tunnel is set up."""


# TODO: Check against a live capture; typed from AMP's OpenAPI `RejectedPeer` alone (#3-56.2ap).
# Every capture has `wireGuardPeersRejected` empty.
class FirewallRejectedPeer(TypedDict):
    """A WireGuard peer AMP's system agent couldn't add, from :attr:`FirewallStatus.wireGuardPeersRejected`."""

    peer: FirewallWireGuardPeer
    reason: str


# TODO: Check against a live capture; typed from AMP's OpenAPI `RejectedPrivateNetworkEntry` alone (#3-72).
# The captures all have `rejected` empty, networks with running members on one spire and across two spires included.
class FirewallRejectedPrivateNetworkEntry(TypedDict):
    """A private network entry AMP's system agent couldn't apply, from :attr:`FirewallPrivateNetworkStatus.rejected`."""

    entry: str
    reason: str


# TODO: Check against a live capture; typed from AMP's OpenAPI `RejectedRule` alone (#3-56.2ap).
# Every capture has `rejected` empty.
class FirewallRejectedRule(TypedDict):
    """A port AMP's system agent couldn't open, from :attr:`FirewallStatus.rejected`."""

    rule: FirewallRule
    reason: str


class FirewallResponse(TypedDict):
    """``GET /api/networking/firewall``, the firewall rules AMP's system agent keeps on the panel's own spire.

    Another spire's firewall can't be read yet.
    """

    running: bool
    """If AMP's system agent runs here.
    - `False` when no agent is installed, or the agent's status is over five minutes old."""
    status: Optional[FirewallStatus]
    "What the agent last applied, `None` when no agent has run here and AMP manages no firewall rules."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `FirewallStatusDto` alone (#3-56.2ap).
    # Every capture has it empty; AMP refuses a shard port it holds itself up front (`shards.error.portReservedByAmp`).
    withheld: list[FirewallWithheldRule]
    "A shard's ports AMP left closed, as it holds the numbers itself."


class FirewallRule(TypedDict):
    """One port AMP opened, from :attr:`FirewallStatus.applied`."""

    port: int
    protocol: str
    """``"Tcp"`` or ``"Udp"``."""
    tag: str
    """eg. ``"panel-web"``, ``"nats"`` or ``"sftp"``."""
    label: str
    """eg. ``"AMP panel"``."""
    scope: str
    """``"Any"`` or ``"HostOnly"``."""
    # TODO: Document `destination` once a capture shows a rule with a destination (#3-75).
    # The 3.0.4 captures all have it empty, ranged ports and a publication's ports included.
    # AMP's OpenAPI doesn't describe it.
    destination: str


class FirewallStatus(TypedDict):
    """The firewall's state as AMP's system agent last applied it, from :attr:`FirewallResponse.status`."""

    schema: int
    generation: int
    backend: str
    """eg. ``"iptables+ip6tables"``."""
    healthy: bool
    applied: list[FirewallRule]
    # TODO: Check against a live capture; typed from AMP's OpenAPI `NetworkStatus` alone (#3-56.2ap).
    # Every capture has it empty, a gateway's tunnel included.
    rejected: list[FirewallRejectedRule]
    wireGuardApplied: list[FirewallWireGuardInterfaceStatus]
    wireGuardRejected: list[FirewallRejectedInterface]
    "The tunnels it couldn't bring up, eg. a new gateway's while AMP puts its agent in place."
    # TODO: Check these two against a live capture; typed from AMP's OpenAPI `NetworkStatus` alone (#3-56.2ap).
    # Every capture has them empty, a gateway's tunnel included.
    wireGuardPeersApplied: list[FirewallWireGuardPeer]
    wireGuardPeersRejected: list[FirewallRejectedPeer]
    gatewayApplied: list[FirewallGatewayRoute]
    "The gateway ports it forwards, on a front spire."
    # TODO: Check these two against a live capture; typed from AMP's OpenAPI `NetworkStatus` alone (#3-56.2ap).
    # Every capture has them empty.
    gatewayRejected: list[FirewallRejectedGatewayRoute]
    privateNetworks: Optional[FirewallPrivateNetworkStatus]
    """The private networks the agent applied, `None` when no private network has a member on this spire."""
    advisories: list[NetworkAdvisory]
    """What the agent warns about on the host, eg. ``"networking.agent.advisory.nftablesOtherTables"`` for nftables
    tables AMP treats as another program's.
    - Empty when the agent has no warning."""
    error: Optional[str]
    updatedAt: str
    stopped: bool
    """If AMP's system agent is stopped or not.
    - `True` while the agent is stopped, which is also when :attr:`FirewallResponse.running` reads `False`."""
    agentVersion: str
    launchContract: int
    """The system agent's contract version, eg. 1.
    - AMP holds back an update that needs a higher contract version, see :attr:`UpdateStatusResponse.systemAgentHold`."""
    # TODO: Document `takesInstallerRequests` once a capture shows it `True` (#3-75).
    # The 3.0.4 captures all have it `False`, on each spire tried. AMP's OpenAPI doesn't describe it.
    takesInstallerRequests: bool


class FirewallWireGuardInterface(TypedDict):
    """A WireGuard tunnel's interface on the host, from :attr:`FirewallRejectedInterface.interface`."""

    interfaceName: str
    """eg. ``"amp-7f7e2fff"``."""


class FirewallWireGuardInterfaceStatus(FirewallWireGuardInterface):
    """A WireGuard tunnel AMP's system agent brought up, from :attr:`FirewallStatus.wireGuardApplied`."""

    installed: bool


# TODO: Check against a live capture; typed from AMP's OpenAPI `WireGuardPeer` and `WireGuardPeerStatus` alone (#3-56.2ap).
# Every capture has `wireGuardPeersApplied` and `wireGuardPeersRejected` empty.
class FirewallWireGuardPeer(TypedDict):
    """The other end of a WireGuard tunnel, from :attr:`FirewallStatus.wireGuardPeersApplied` and :attr:`FirewallRejectedPeer.peer`."""

    interfaceName: str
    publicKey: str
    allowedIp: str


# TODO: Check against a live capture; typed from AMP's OpenAPI `WithheldPortRule` alone (#3-56.2ap).
# Every capture has `withheld` empty.
class FirewallWithheldRule(TypedDict):
    """A shard's port AMP left closed as it holds the number itself, from :attr:`FirewallResponse.withheld`.

    The shard can't be reached on that port until it moves to another.
    """

    shardId: str
    shardName: Optional[str]
    "`None` when the panel has no record of the shard."
    source: str
    """What asked for the rule: ``"Shard"``, ``"Publication"`` or ``"Gateway"``."""
    port: int
    protocol: str
    """``"TCP"`` or ``"UDP"``."""
    kind: str
    """Which of AMP's own listeners holds the port: ``"Panel"``, ``"Bus"``, ``"Sftp"``, ``"EntryNodeBootstrap"``,
    ``"WireGuardTunnel"``, ``"TunnelProbe"`` or ``"PrivateNetworkHub"``."""


class GatewayConflict(TypedDict):
    """A shard port that clashes on the front spire, from :attr:`GatewayPreflightResponse.conflicts`.

    A gateway maps the shard's ports one to one onto the front spire, so it is the shard's port that has to move.
    """

    port: int
    protocol: str
    """``"TCP"``, ``"UDP"`` or ``"Both"``."""
    portRef: str
    """The shard port's name in its template, eg. ``"ServerPort"``."""
    heldBy: str
    """What holds the port on the front spire, eg. ``"Publication"``."""
    holderName: str
    "Its name, eg. the shard a publication forwards to."
    suggestedPort: int
    "A port that is free on the front spire."


class GatewayEgressRequest(TypedDict):
    """The body of ``PUT /api/networking/gateways/{id}/egress``."""

    egressAllowList: list[str]


class GatewayEligibilityResponse(TypedDict):
    """``GET /api/networking/gateway-eligibility``, what can take part in a gateway."""

    containerShardIds: list[str]
    gatewayFrontSpireIds: list[str]
    """A spire is listed once its ``"spire.publicHost"`` setting is set."""


class GatewayPreflightResponse(TypedDict):
    """``POST /api/networking/gateways/preflight``, what stands in the way of a gateway."""

    # TODO: Drop the field doc once AMP's preflight checks what the create checks (U20b, U20c).
    # As of AMP 3.0.1 it still sends no conflicts for gateways the create refuses.
    conflicts: list[GatewayConflict]
    """The shard's ports that a publication on the front spire already holds.
    - A publication of the shard's own ports isn't a conflict.
    - Run :meth:`NetworkModule.preflight_gateway` before :meth:`NetworkModule.create_gateway` to see these conflicts.
    - An empty list doesn't mean :meth:`NetworkModule.create_gateway` will accept the gateway, as the preflight skips
      most of the create's checks."""


class GatewayRequest(TypedDict):
    """The body of ``POST /api/networking/gateways`` and ``POST /api/networking/gateways/preflight``."""

    shardId: str
    frontSpireId: str


class GatewayResponse(TypedDict):
    """One gateway from ``GET /api/networking/gateways``.

    Making a gateway answers with a :class:`GatewayResponse` too (201).
    A gateway is a shard's route over a WireGuard tunnel between its spire and a front spire.
    """

    id: str
    shardId: str
    shardName: str
    frontSpireId: str
    frontSpireName: str
    enabled: bool
    egressAllowList: list[str]
    """The private IPv4 networks the shard may reach through the front spire, eg. ``["192.168.4.0/24"]``. See
    :meth:`NetworkModule.set_gateway_egress`. Empty for the internet only."""
    createdAt: str
    status: Optional[GatewayStatus]
    """`None` for the first seconds after the gateway is made.
    - :meth:`NetworkModule.get_gateways` returns the status once AMP starts setting up the route."""
    # TODO: Reword the field doc once a running shard routes without a restart (U26e).
    # As of AMP 3.0.2 a shard that was running still routes only after it restarts.
    runningWithoutRoute: bool
    """If the shard has to restart before its traffic goes through the gateway or not.
    - `True` for a shard that was running as AMP made the route."""


class GatewayStatus(TypedDict):
    """A gateway's state, from :attr:`GatewayResponse.status`."""

    bindingId: str
    "The gateway's `id`."
    state: str
    """As AMP sends it, a :class:`GatewayState` value, eg. ``"Active"``. `GatewayState(state)` gives the enum member."""
    # TODO: Check a `None` address once a capture shows one (#3-56.2o).
    # AMP's OpenAPI `ShardGatewayBindingStatus` allows `null`, and every captured status had the address.
    address: Optional[str]
    """The shard's address on the tunnel, eg. ``"10.83.0.10"``.
    - `None` until AMP gives the shard an address.
    - AMP gives the shard its address before the gateway's first status."""
    error: Optional[str]
    """Why it's at :attr:`GatewayState.fault`, eg. ``"The tunnel this server routes over is not up."``."""
    updatedAt: str


class HealthStatusResponse(TypedDict):
    """``GET /api/health/status``, which needs no session.

    `phase` runs through the first-run setup (``"setup-database"``, ``"setup-admin"``, ``"preview-licence"``) to ``"ready"``.
    Right after AMP has set up its own message bus, `phase` reads ``"starting"`` for a few seconds before ``"setup-admin"``.
    A panel with no licence reads ``"preview-licence"`` again.
    A machine joining as a spire reads ``"starting"`` until its enrolment is approved.
    """

    phase: str
    message: Optional[str]
    """A translation key, eg. ``"auth.setup.joining.awaitingApproval"`` while a joining machine waits for
    :meth:`EnrollmentModule.approve_spire_enrollment`."""
    preview: Optional[PreviewStatus]
    "Set on a preview build."
    messageParams: Optional[dict[str, str]]
    """Values for the `message` translation, eg. the `fingerprint` the panel's admin compares before approving."""
    plainText: bool
    "If this request came over plain HTTP from a public address, which the login page warns about."


# TODO: Check against a live capture; typed from AMP 3.0.4's OpenAPI `HiddenDeletedShards` alone (#3-75).
# It needs a deleted shard the logged in user can't view. The captures were all read as the admin, with `hiddenDeleted` empty.
class HiddenDeletedShards(TypedDict):
    """The deleted shards of one datastore the logged in user can't view, from :attr:`SpireUsageResponse.hiddenDeleted`."""

    datastoreId: str
    count: int
    sizeMb: int
    "The disk space the shards take, in MB as the spire's usage scan measures it."


class HTTPSCheck(TypedDict):
    """One check from :attr:`HTTPSCheckResponse.checks`."""

    key: str
    """The check's fixed name, which the web panel shows as the check's label.
    - AMP's docs don't list the names a check can have."""
    state: str
    """As AMP sends it, a :class:`HTTPSCheckState` value, eg. ``"Done"`` or ``"Failed"``. `HTTPSCheckState(state)` gives the
    enum member."""
    code: Optional[str]
    """A translation key for the result, eg. ``"https.check.resolved"`` or ``"https.check.addressMismatch"``."""
    params: Optional[dict[str, str]]
    "Values for the `code` translation, eg. `host`, `expected` and `found` on an address mismatch."


class HTTPSCheckResponse(TypedDict):
    """``POST /api/https/check``, if a domain name is ready for AMP's own HTTPS setup."""

    hostName: Optional[str]
    """The name as AMP normalised it, `None` for one that isn't a domain name (`outcome` ``"invalid"``)."""
    outcome: str
    """eg. ``"elsewhere"``, for a name that points at another address than the panel's public one, or ``"invalid"``,
    with the first check's `code` saying why, eg. ``"https.name.characters"``."""
    checks: list[HTTPSCheck]
    reachability: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` or ``"Cgnat"``."""
    externalAddress: Optional[str]
    """The panel's public IP address, `None` when AMP didn't learn it, eg. for an ``"invalid"`` name."""
    internalAddress: Optional[str]
    """The panel's address on its own network, `None` when AMP didn't learn it, eg. for an ``"invalid"`` name."""
    addresses: list[str]
    "The addresses the name resolved to."


class HTTPSSetupStatusResponse(TypedDict):
    """``GET /api/https/setup/status``, the progress of AMP's own HTTPS setup."""

    phase: str
    """``"idle"``, ``"running"``, ``"done"`` (configured) or ``"failed"`` (nothing configured)."""
    hostName: Optional[str]
    checks: list[HTTPSCheck]
    url: Optional[str]
    "The panel's address through AMP's own HTTPS once it's configured."
    certificateVerified: bool
    updatedUtc: str
    """``"0001-01-01T00:00:00+00:00"`` before any setup."""


class HTTPSStateResponse(TypedDict):
    """``GET /api/https``, the panel's HTTPS setup. Setting and clearing the own proxy answer with it too."""

    mode: str
    """``"none"``, ``"managed"`` (AMP's own HTTPS, through Caddy) or ``"ownProxy"`` (:meth:`HTTPSModule.set_own_proxy`)."""
    hostName: Optional[str]
    url: Optional[str]
    certificateVerified: bool
    agentPresent: bool
    agentSupported: bool
    panelExposed: bool
    entryNode: bool
    externalAddress: str
    "The panel's public IP address."
    reachability: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` or ``"Cgnat"``."""
    internalAddress: str
    "The panel's address on its own network."
    ipv6Address: Optional[str]
    "A public IPv6 address of the machine's, `None` when the machine has no public IPv6 address."
    trustedProxies: list[str]
    "The reverse proxies AMP takes forwarded headers from, set by :meth:`HTTPSModule.set_own_proxy`."
    serveFrontend: bool
    "If AMP serves the web app as well as its API or not."
    running: bool
    "If a setup is running."
    untrustedProxy: Optional[str]
    """The address of a proxy AMP doesn't trust that this request came through, `None` when the request came through
    no such proxy.
    - AMP trusts only the proxies in `trustedProxies`, and ignores the forwarded headers of any other proxy.
    - Sign-ins and audit events then record the untrusted proxy's address."""


class HubTokenResponse(TypedDict):
    """``POST /api/auth/hub-token``, a short lived token for the SignalR hub (about 60 seconds)."""

    token: str
    expiresAt: str


class InviteAcceptedResponse(TypedDict):
    """``POST /api/invites/accept``, which needs no session. It makes the account and logs it in.

    The token is a live session for the new user, like :class:`TokenResponse`.
    """

    token: str
    expiration: str
    droppedRoles: list[str]
    """The names of the invite's roles the new user didn't get, as the inviting admin no longer holds every permission
    in the role. A role deleted since the invite was made is left out without being listed."""


class InviteAcceptRequest(TypedDict):
    """The body of ``POST /api/invites/accept``."""

    token: str
    email: str
    password: str
    displayName: Optional[str]
    locale: str


class InvitePreviewResponse(TypedDict):
    """``POST /api/invites/preview``, which needs no session."""

    userName: str
    displayName: Optional[str]


class InviteRequest(TypedDict):
    """The body of ``POST /api/invites``."""

    userName: str
    displayName: Optional[str]
    roleIds: list[str]
    expiresInHours: int


class InviteResponse(TypedDict):
    """One invite from ``GET /api/invites``."""

    id: str
    userName: str
    "The username the new account gets."
    displayName: Optional[str]
    roleIds: list[str]
    createdByName: Optional[str]
    """The name of the admin who made the invite, or who last gave the invite a new code with
    :meth:`AccountModule.rearm_invite`.
    - `None` when AMP didn't record the admin."""
    createdAt: str
    expiresAt: str
    accepted: bool
    acceptedAt: Optional[str]
    status: str
    """``"pending"``, ``"expired"`` or ``"accepted"``. A revoked invite leaves the list."""


class InviteTokenResponse(TypedDict):
    """``POST /api/invites`` (201) and ``POST /api/invites/{id}/rearm``, an invite with its code."""

    invite: InviteResponse
    token: str
    """The invite code to hand to the new user.
    - :meth:`AccountModule.rearm_invite` gives the invite a new code, and the old code stops working."""


class LicenceAgreementResponse(TypedDict):
    """``GET /api/licence/terms/agreement``, the licence terms a key may need accepted."""

    version: int
    "The current `termsVersion`, eg. 2."
    language: str
    title: str
    """eg. ``"AMP 2 to AMP 3 Licence Migration"``."""
    markdown: str
    "The terms, as Markdown."
    hash: str
    "The `agreementHash` a :class:`LicenceTermsAcceptance` sends back."
    fallbackFrom: Optional[str]
    """The language asked for when AMP had to send English instead, eg. ``"fr"``."""
    attestation: str
    "The sentence the person accepting the terms agrees to, sent back in a :class:`LicenceTermsAcceptance`."


class LicenceQueryResponse(TypedDict):
    """``POST /api/licence/query``, what a key gives, without activating it."""

    productName: str
    gradeName: str
    expires: Optional[str]
    "`None` for a lifetime licence."
    usage: int
    """How many installations already use the key.
    - A key can cover several installations."""
    alreadyActive: bool
    """If the key's edition is active here already.
    - Activating the key again refreshes the edition."""
    eligible: bool
    termsRequired: bool
    "If activating the key needs a terms acceptance."
    termsVersion: int
    requiredTermsVersion: int
    issuedAt: str


class LicenceResponse(TypedDict):
    """One licence from :attr:`LicenceStatusResponse.licences`, or the one ``POST /api/licence`` activated (201)."""

    spireId: str
    "The spire the licence is active on."
    spireName: str
    gradeId: str
    productName: str
    gradeName: str
    """eg. ``"Beta Preview"``."""
    state: str
    """What the activation file says alone: ``"Valid"``, ``"Expired"`` or ``"Invalid"``."""
    standing: str
    """What counts, with the licence service's last answer: ``"Active"``, ``"Grace"``, ``"Lapsed"``, ``"Revoked"``,
    ``"Disabled"``, ``"Unrecognised"``, ``"OutOfTouch"``, ``"Invalid"`` or ``"TermsRequired"``. Only ``"Active"`` and
    ``"Grace"`` allow shards."""
    expires: Optional[str]
    "`None` for a lifetime licence."
    graceEnds: Optional[str]
    "The web panel shows it as a date."
    usage: int
    limitKnown: bool
    shardLimit: Optional[int]
    "`None` until the licence service has answered, eg. 50."
    keyShardsTotal: Optional[int]
    "`None` until the licence service has answered."
    issuedAt: Optional[str]
    "`None` until the licence service has answered."
    termsVersion: Optional[int]
    "`None` until the licence service has answered."
    requiredTermsVersion: Optional[int]
    "`None` until the licence service has answered."


class LicenceStatusResponse(TypedDict):
    """``GET /api/licence``, the panel's licences and how many shards they allow."""

    licences: list[LicenceResponse]
    "Empty until a key is activated."
    shardCount: int
    otherInstallationShards: int
    licensed: bool
    confirmed: bool
    shardLimit: Optional[int]
    "0 with no licence, and `None` just after activating one until the licence service answers."
    shardCeiling: Optional[int]
    "0 with no licence, and `None` just after activating one until the licence service answers. It can be above the limit."
    lastVerifiedAt: Optional[str]
    "`None` until the licence service has answered."
    usingMockClient: bool


class LicenceTermsAcceptance(TypedDict):
    """The terms acceptance :meth:`LicenceModule.activate_licence` and :meth:`LicenceModule.accept_licence_terms` send.

    Its keys come from the web panel's code. AMP's checks on :meth:`LicenceModule.accept_licence_terms` require `agreementHash`,
    `attestation` and `locale`, not `termsVersion` or `clickedAt`. Fill it from :class:`LicenceAgreementResponse`.
    """

    termsVersion: int
    "The agreement's `version`."
    agreementHash: str
    "The agreement's `hash`."
    attestation: str
    "The agreement's `attestation`."
    locale: str
    """The language the terms were read in, eg. ``"en"``."""
    clickedAt: str
    "When the terms were accepted, ISO 8601."


class LicenceTermsRequest(LicenceTermsAcceptance):
    """The body of ``POST /api/licence/{spire_id}/{grade_id}/terms``: the acceptance and the key."""

    key: str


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


class LoginRequest(TypedDict):
    """The body of ``POST /api/auth/login``."""

    username: str
    password: str
    rememberMe: bool


class MessageBusService(TypedDict):
    """The message bus's own process, from :attr:`MessageBusStatsResponse.service`, as the record it leaves says.

    The fields AMP reads from that record are `None` while there's none, `condition` ``"Absent"``.
    """

    condition: str
    """``"Absent"``, ``"Stale"``, ``"Stopped"``, ``"Idle"``, ``"Blocked"``, ``"Running"``, ``"Backoff"`` or
    ``"CrashLoop"``."""
    pid: int
    startedAtUtc: Optional[str]
    binaryVersion: Optional[str]
    configHash: Optional[str]
    configCurrent: bool
    """If the bus runs the config file as it is now.
    - `False` while a restart AMP asked for is pending."""
    fileStoreBytes: Optional[int]
    lastExitReason: Optional[str]
    "Why the last bus process is gone, or what the service waits for."
    updatedAtUtc: Optional[str]
    serviceVersion: Optional[str]
    """eg. ``"amp3-host 3.0.0.6+f3d1a77cea"``."""
    serviceUp: bool


class MessageBusStatsResponse(TypedDict):
    """``GET /api/support/message-bus-stats``, the NATS message bus's figures.

    With no connection to the message bus, AMP answers with empty fields, without an error.
    - `state` isn't ``"Open"``.
    - `serverId`, `serverName` and `serverVersion` are `None`.
    - `rttMs`, `jsStorageBytes`, `jsApiTotal` and `jsApiErrors` are `None`.
    - `service` is `None`.
    """

    state: str
    """``"Open"``, ``"Closed"``, ``"Reconnecting"`` and the like."""
    serverId: Optional[str]
    "The first 8 characters of the message bus's ID."
    serverName: Optional[str]
    serverVersion: Optional[str]
    clusterName: Optional[str]
    "`None` when the message bus isn't in a cluster."
    rttMs: Optional[float]
    "Measured on the call."
    jetStreamAvailable: bool
    jsStreams: int
    jsConsumers: int
    jsStorageBytes: Optional[int]
    jsApiTotal: Optional[int]
    jsApiErrors: Optional[int]
    service: Optional[MessageBusService]


class MessageErrorResponse(TypedDict):
    """The body of the 401 for a refused ``POST /api/auth/login``.

    The text is the same for a wrong password or an unknown user.
    """

    message: str


class MonitoringThresholdsResponse(TypedDict):
    """``GET /api/monitoring/thresholds``, when the web panel warns about load, from the monitoring settings."""

    cpuWarningPercent: int
    cpuHighPercent: int
    ramWarning: str
    """Free memory with its unit, eg. ``"20%"``."""
    ramHigh: str
    diskWarning: str
    """Free disk with its unit, eg. ``"16GB"``."""
    diskHigh: str
    diskWarningShare: int
    diskHighShare: int


class NetworkAdvisory(TypedDict):
    """A warning from AMP's system agent about the host, from :attr:`FirewallStatus.advisories`."""

    code: str
    """A dotted translation key, eg. ``"networking.agent.advisory.nftablesOtherTables"``."""
    params: dict[str, str]
    """Values for the `code` translation, eg. ``{"tables": "inet amp3pn"}``."""


class NetworkProbe(TypedDict):
    """How the panel's machine reaches the internet, from :attr:`SetupNetworkResponse.probe`."""

    type: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` or ``"Cgnat"``. AMP's docs say game servers behind ``"Nat"`` need a port
    forward, and game servers behind ``"Cgnat"`` need a tunnel."""
    internalIp: Optional[str]
    "The machine's network address, `None` when AMP couldn't work the address out."
    externalIp: Optional[str]
    "The machine's public address, `None` when AMP couldn't work the address out."


class NetworkStatusData(TypedDict):
    """The raw form of a :class:`NetworkStatus`, from the spire hub's `NetworkStatus` event.

    AMP sends the status as a JSON string with PascalCase keys, and the library adds `kind`. Each `kind` sends its own
    keys.
    """

    kind: str
    """``"publication"``, ``"tunnel"`` or ``"gateway"``."""
    PublicationId: NotRequired[str]
    "On a publication."
    TunnelId: NotRequired[str]
    "On a tunnel."
    BindingId: NotRequired[str]
    "On a gateway."
    State: NotRequired[str]
    "A :class:`PublicationState` name on a publication, or a :class:`GatewayState` name on a gateway."
    TargetSpireId: NotRequired[str]
    "On a publication."
    ResolvedPort: NotRequired[int]
    "On a publication."
    TunnelPhase: NotRequired[Optional[str]]
    "On a publication."
    Up: NotRequired[bool]
    "On a tunnel."
    RttMs: NotRequired[float]
    "On a tunnel."
    Phase: NotRequired[str]
    "On a tunnel."
    Address: NotRequired[str]
    "On a gateway."
    FaultSpireId: NotRequired[Optional[str]]
    "On a publication and a tunnel."
    Error: Optional[str]


class PanelUpdateResponse(TypedDict):
    """``POST /api/updates/apply``, the panel's update to a newer AMP."""

    taskId: str
    """The update's task, which can't be followed: :meth:`TaskModule.get_task` answers 404 for the task, before the panel
    restarts and after. Watch :meth:`PlatformModule.get_health_status` instead."""


class PasskeyFlowResponse(TypedDict):
    """``POST /api/auth/passkey/begin`` and ``POST /api/profile/passkeys/register/begin``, a WebAuthn ceremony to answer."""

    flowId: str
    "Sent back with the answer to ``.../complete`` (or ``/api/auth/passkey/abandon``)."
    options: dict[str, Any]
    "The WebAuthn options, base64url encoded, for ``navigator.credentials.get`` or ``navigator.credentials.create``."


class PasskeyLoginRequest(TypedDict):
    """The body of ``POST /api/auth/passkey/complete``."""

    flowId: str
    response: Mapping[str, Any]
    "The WebAuthn assertion, as the browser's `PublicKeyCredential` JSON."
    rememberMe: bool


class PasskeyRegisteredResponse(TypedDict):
    """``POST /api/profile/passkeys/register/complete``."""

    passkey: PasskeyResponse
    session: Optional[TokenResponse]
    "A full session in place of an enrolment-only session, `None` from a full session."


class PasskeyRegisterRequest(TypedDict):
    """The body of ``POST /api/profile/passkeys/register/complete``."""

    flowId: str
    response: Mapping[str, Any]
    "The WebAuthn attestation, as the browser's `PublicKeyCredential` JSON."
    name: str


class PasskeyRequiredResponse(TypedDict):
    """A ``POST /api/auth/login`` answer for an account that needs a second factor.

    The answer carries no token.
    AMP sends it when the passkey policy is ``"Required"`` and the account has a passkey. A recovery code to
    ``POST /api/auth/login/second-factor`` finishes the login.
    """

    passkeyRequired: Literal[True]


class PasskeyResponse(TypedDict):
    """One passkey from ``GET /api/profile/passkeys``."""

    id: str
    credentialId: str
    "The WebAuthn credential ID, base64url."
    name: str
    createdAt: str
    lastUsedAt: Optional[str]
    backupEligible: bool
    usable: bool


class PasswordChangeRequiredResponse(TypedDict):
    """A ``POST /api/auth/login`` answer for an account that has to change its password first.

    The answer carries no token.
    """

    passwordChangeRequired: Literal[True]
    reason: str
    """eg. ``"forced"``, for a user created with `requirePasswordChange`."""


class PasswordChangeRequest(TypedDict):
    """The body of ``POST /api/profile/password``."""

    currentPassword: str
    newPassword: str


class PasswordPolicyResponse(TypedDict):
    """``GET /api/auth/password-policy``, which needs no session."""

    requiredLength: int
    requiredUniqueChars: int
    requireUppercase: bool
    requireLowercase: bool
    requireDigit: bool
    requireNonAlphanumeric: bool


class PermissionNode(TypedDict):
    """One permission AMP knows about, from :attr:`PermissionsResponse.catalog`."""

    node: str
    "eg. ``power.start``."
    scope: str
    """``"Platform"``, ``"Shard"`` or ``"Spire"``."""
    dangerous: bool
    pathScopable: bool
    byNameOnly: bool


class PermissionsResponse(TypedDict):
    """``GET /api/me/permissions``, the session user's grants plus the whole permission catalog."""

    grants: list[str]
    """The permissions the logged in user holds.
    - ``">"`` stands for every permission, which the admin holds.
    - Empty when the logged in user has no roles."""
    catalog: list[PermissionNode]
    roleIds: list[str]


class PlatformWarningResponse(TypedDict):
    """One of the panel's warnings, from ``GET /api/monitoring/platform-warnings``."""

    id: str
    """The warning's code and its params joined, eg. ``"platform.warning.ipv6BlackHoled|vm5"``.
    - :meth:`PlatformModule.acknowledge_platform_warning` takes this ID."""
    code: str
    """A dotted key, eg. ``"platform.warning.ipv6BlackHoled"``."""
    params: dict[str, str]
    """Values for `code`'s text, eg. ``{"machine": "vm5"}``."""
    message: str
    dismissable: bool
    """If the warning can be acknowledged or not.
    - A warning that needs action can't be acknowledged."""


class PortClaimFreePorts(TypedDict):
    """The lowest free port for each protocol on a spire, from :attr:`PortClaimsResponse.freePorts`.

    - Each port is the first of a block of free ports in a row.
    - The block's size is the `consecutive_ports` given to :meth:`SpireModule.get_spire_port_claims`.
    - A protocol with no free block of that size reads `None`.
    """

    TCP: Optional[int]
    UDP: Optional[int]
    Both: Optional[int]
    "The lowest port free for TCP and UDP alike."


class PortClaimResponse(TypedDict):
    """One port something holds on a spire, from :attr:`PortClaimsResponse.claims`."""

    kind: str
    """What holds the port, eg. ``"SpireService"`` or ``"Publication"``.
    - A publication of a block of ports claims each port of the block."""
    port: int
    protocol: str
    """eg. ``"Both"``."""
    shardId: Optional[str]
    holderName: Optional[str]
    """The shard's name on a shard's claim, eg. a publication's. `None` on AMP's own services, which `service` names."""
    service: Optional[str]
    """Which of AMP's own listeners holds the port, as :attr:`FirewallWithheldRule.kind` names them, eg. ``"Panel"`` or
    ``"WireGuardTunnel"``.
    - `None` on a shard's claim, eg. a publication's."""


class PortClaimsResponse(TypedDict):
    """``GET /api/networking/spires/{id}/port-claims``, the ports held on a spire and the lowest free port.

    An idle spire lists hundreds of claims, mostly for WireGuard tunnels.
    """

    claims: list[PortClaimResponse]
    freePorts: PortClaimFreePorts


class PreferencesData(TypedDict):
    """The raw form of a :class:`Preferences`, from ``GET /api/users/me/preferences``."""

    theme: Optional[str]
    locale: Optional[str]
    favouriteAppSlugs: list[str]
    pinnedShardIds: list[str]
    notifyOnStateChange: Optional[bool]
    notifyOnUpdateAvailable: Optional[bool]
    compactShardHeader: Optional[bool]
    hideUnroutedShards: Optional[bool]
    hidePrivatePorts: Optional[bool]
    fileDetailsWidth: Optional[int]
    ampExperience: Optional[str]
    "A :class:`UserExperienceLevel` name."
    showTutorials: Optional[bool]
    tutorialPromptDismissed: Optional[bool]
    tutorialsCompleted: list[str]
    accessibilityHintsEnabled: Optional[bool]
    onboardingCompleted: Optional[bool]
    reducedMotion: Optional[bool]
    analyticsEnabled: Optional[bool]
    streamerMode: Optional[bool]
    timeFormat: Optional[str]
    "A :class:`TimeFormat` name."


class PreviewStatus(TypedDict):
    """The preview build's countdown in :class:`HealthStatusResponse`."""

    expiresAt: str
    daysRemaining: Optional[int]
    """The days left, counted from the time the licence service vouched for, so a wrong machine clock doesn't change
    the count.
    - `None` until the licence service first answers."""
    reason: Optional[str]
    """Why the build is blocked, one of ``"expired"``, ``"clockWrong"``, ``"unreachable"`` or ``"unstamped"``.
    - `None` while the build runs normally."""
    update: Optional[PreviewUpdate]
    "Often `None`."


class PreviewUpdate(TypedDict):
    """The preview build's update check in :class:`PreviewStatus`."""

    state: str
    """``"current"``, ``"available"``, ``"installing"`` (an expired build putting the newer one in place) or ``"failed"``."""
    version: Optional[str]
    "The newer version, when a newer version exists."
    stream: Optional[str]
    reason: Optional[str]
    """An ``"updates.error.*"`` key on ``"failed"``."""


class Principal(TypedDict):
    """Who or what did something, from a running task or an audit event.

    The raw form of a :class:`TaskPrincipal`, from :attr:`RunningTaskData.principal` and :attr:`RunningTaskData.rootPrincipal`.
    """

    kind: int
    "eg. 0 for a user and 1 for AMP itself."
    userId: Optional[str]
    userDisplayName: Optional[str]
    onBehalfOfUserId: Optional[str]
    onBehalfOfUserDisplayName: Optional[str]
    systemSource: Optional[str]
    """The part of AMP that did it, eg. ``"Auth"`` or ``"Reconciler"``, when `kind` is 1."""


class PrivateNetworkMember(TypedDict):
    """A shard in a private network, from :attr:`PrivateNetworkResponse.members`."""

    shardId: str
    shardName: str
    spireId: str
    "The spire the shard is assigned to."
    address: str
    """The shard's address in the network, eg. ``"10.84.0.1"``.
    - The shard keeps the address wherever it runs, eg. after a move to another spire."""
    hostName: Optional[str]
    """The name the other members reach the shard by, eg. ``"my-shard-ff39eb2a.my-net.amp.internal"``.
    - `None` when the shard's slug is longer than a DNS label holds."""
    running: bool
    "If the shard is running or not."
    restartToApply: bool
    """`True` when the shard has to start again before the membership takes effect.
    - :meth:`NetworkModule.add_private_network_member` says when a member has to start again."""


class PrivateNetworkPath(TypedDict):
    """How one spire reaches another spire with members of the same network, from :attr:`PrivateNetworkSpireStatus.paths`."""

    peerSpireId: str
    "The peer spire the path leads to, from the reporting spire :attr:`PrivateNetworkSpireStatus.spireId`."
    kind: str
    """As AMP sends it, a :class:`PrivateNetworkPathKind` value, eg. ``"Direct"``. `PrivateNetworkPathKind(kind)` gives the
    enum member."""
    tunnelId: Optional[str]
    "The tunnel the reporting spire sends on, see :meth:`NetworkModule.get_tunnels`. `None` when there's no path."
    viaSpireId: Optional[str]
    """The entry node in between, on a :attr:`PrivateNetworkPathKind.via_entry_node` path.
    - `None` on any other path."""
    up: bool
    "If the tunnel the path sends on is up or not."


class PrivateNetworkResponse(TypedDict):
    """One private network from ``GET /api/networking/private-networks``. Making a network or adding a member answers with it."""

    id: str
    name: str
    label: str
    """The network's part of each member's :attr:`PrivateNetworkMember.hostName`, made from `name`, eg. ``"my-net"``."""
    subnet: str
    """The network's /24, eg. ``"10.84.0.0/24"``."""
    createdAt: str
    members: list[PrivateNetworkMember]
    "The member shards, sorted by name."
    statuses: list[PrivateNetworkSpireStatus]
    """The paths between the spires that host members, as each spire has reported its own paths.
    - Empty until a member runs on the network, eg. a member added while running joins only at its next start.
    - A network on one spire lists that spire with no `paths`."""


class PrivateNetworkSpireStatus(TypedDict):
    """One spire's view of a private network's paths, from :attr:`PrivateNetworkResponse.statuses`."""

    networkId: str
    spireId: str
    "The reporting spire."
    paths: list[PrivateNetworkPath]
    updatedAt: str


class ProblemDetailsResponse(TypedDict):
    """ASP.NET's validation error body (RFC 9110), eg. the 400 for a ``POST /api/auth/login`` with no username."""

    type: str
    title: str
    status: int
    errors: dict[str, list[str]]
    """The field name, as AMP spells it (``"Username"``), to its errors."""
    traceId: str


class ProfileRequest(TypedDict):
    """The body of ``PUT /api/profile``."""

    displayName: Optional[str]
    email: NotRequired[str]


class ProfileResponse(TypedDict):
    """``GET /api/profile``, the session user's own account."""

    id: str
    userName: str
    displayName: Optional[str]
    email: Optional[str]
    "`None` when the account has no email address. AMP doesn't check that the value is an email address."
    emailConfirmed: bool


class ProfileSessionResponse(TypedDict):
    """One of the logged in user's sessions, from ``GET /api/profile/sessions``."""

    id: str
    createdAt: str
    lastSeenAt: str
    expiresAt: str
    remoteIp: str
    """IPv4 comes as an IPv6 mapped address, eg. ``"::ffff:192.0.2.1"``."""
    userAgent: str
    isCurrent: bool
    "If it's the session this request came from."


class PublicationRequest(TypedDict):
    """The body of ``POST /api/networking/publications``."""

    frontSpireId: str
    publicPort: int
    shardId: str
    portRef: str
    frontPublicHost: NotRequired[str]
    """The front spire's ``"spire.publicHost"`` setting to keep, when the front spire has no public host yet."""


class PublicationResponse(TypedDict):
    """One public port forward from ``GET /api/networking/publications``.

    Making or changing a publication answers with a :class:`PublicationResponse` too.
    """

    id: str
    frontSpireId: str
    """The spire players connect to.
    - The front spire can be the shard's own spire, which forwards the public port to the shard without a tunnel."""
    publicPort: int
    "The public port, the first of the block for a shard port with a `range` over 1."
    range: int
    "How many ports in a row from `publicPort` the publication forwards, 1 for a single port."
    protocol: str
    """eg. ``"UDP"`` or ``"Both"`` (TCP and UDP), taken from the shard's port."""
    shardId: str
    portRef: str
    """The shard port's name in its template, eg. ``"ServerPort"``."""
    enabled: bool
    createdAt: str
    # TODO: Drop the last sentence once AMP answers a change with the new status (U26c).
    # As of AMP 3.0.1 a publication turned off is still answered with its old `Active` status.
    status: Optional[PublicationStatus]
    """`None` for the first seconds after the publication is made.
    - :meth:`NetworkModule.get_publications` returns the status once AMP starts setting up the forward.
    - The reply of :meth:`NetworkModule.update_publication` can carry the old status."""


class PublicationStatus(TypedDict):
    """A port forward's state, from :attr:`PublicationResponse.status`."""

    publicationId: str
    state: str
    """As AMP sends it, a :class:`PublicationState` value, eg. ``"Active"``. `PublicationState(state)` gives the enum member."""
    targetSpireId: str
    "The shard's spire; all zeros while the forward is disabled."
    resolvedPort: int
    """The shard's port now, which can differ from its port when the forward was made, eg. after a move.
    - 0 while the forward is disabled."""
    bytesIn: int
    bytesOut: int
    activeFlows: int
    tunnelPhase: Optional[str]
    """The tunnel's :attr:`TunnelStatus.phase` through another spire, eg. ``"Provisioning"`` or ``"AgentRejected"``.
    - `None` once the tunnel is active."""
    faultSpireId: Optional[str]
    "The spire at fault, with `error` saying why."
    error: Optional[str]
    """eg. ``"The file does not exist."`` while a first tunnel's agent is set up."""
    updatedAt: str


class PublicationUpdateRequest(TypedDict):
    """The body of ``PUT /api/networking/publications/{id}``. A key left out keeps the publication's value."""

    enabled: NotRequired[bool]
    publicPort: NotRequired[int]


class ReasonErrorResponse(TypedDict):
    """The 401 body of a refused ``POST /api/auth/login/second-factor``, eg. a wrong or already used recovery code."""

    message: str
    reason: str
    """A dotted translation key, eg. ``"auth.login.recoveryCodeRejected"``. Other errors send the key as `code`."""


class RecoveryCodesResponse(TypedDict):
    """``POST /api/profile/recovery-codes``, a new set of codes. It replaces any earlier set."""

    codes: list[str]
    """10 codes of 14 characters.
    - Each code works once.
    - AMP never shows the codes again."""


class RecoveryCodesStatusResponse(TypedDict):
    """``GET /api/profile/recovery-codes``."""

    remaining: int
    total: int
    generatedAt: Optional[str]
    low: bool
    "Set when few codes remain (and when none were ever made)."


class RevokedSessionsResponse(TypedDict):
    """``DELETE /api/profile/sessions/others``, which answers 200 with a body."""

    revoked: int
    "How many sessions it ended."


class RoleRequest(TypedDict):
    """The body of ``POST /api/roles``."""

    name: str
    description: str
    permissions: list[str]


class RoleResponse(TypedDict):
    """One role from ``GET /api/roles`` or ``GET /api/roles/{id}``. Creating or updating a role answers with the role too."""

    id: str
    name: str
    description: Optional[str]
    "`None` for a role made with no description."
    permissions: list[str]
    """Permission strings, eg. ``"users.read"`` or ``"spire.*.shard.*.view"``.

    A leading ``-`` denies the permission. AMP stores them as given, without checking they exist.
    """
    ownerUserId: Optional[str]
    "The ID of the user who made the role, `None` when AMP didn't record the role's creator."
    createdAt: str
    memberCount: int
    """How many users are members of the role.
    - Each member loses the role's permissions when the role is deleted."""


class RoleUpdateRequest(TypedDict):
    """The body of ``PUT /api/roles/{id}``. A key left out keeps the role's value."""

    name: NotRequired[str]
    description: NotRequired[str]
    permissions: NotRequired[list[str]]


class RunningSubTaskData(TypedDict):
    """The raw form of a :class:`RunningSubTask`, from :attr:`RunningTaskData.subTasks`."""

    name: str
    nameCode: Optional[str]
    progressPercent: int
    isIndeterminate: bool
    message: Optional[str]
    messageCode: Optional[str]
    messageParams: Optional[dict[str, str]]
    state: int
    "A :class:`TaskState` number."
    targetId: Optional[str]


class RunningTaskData(TypedDict):
    """The raw form of a :class:`RunningTask`, from the tasks hub's `TaskUpsert` event and ``GET /api/running-tasks``."""

    id: str
    tenantId: str
    type: str
    name: str
    nameCode: Optional[str]
    nameParams: Optional[dict[str, str]]
    message: Optional[str]
    messageCode: Optional[str]
    messageParams: Optional[dict[str, str]]
    progressPercent: int
    isIndeterminate: bool
    state: int
    "A :class:`TaskState` number."
    isCancellable: bool
    isPrimary: bool
    principal: Principal
    visibility: int
    targetType: str
    targetId: str
    correlationId: WrappedID
    causationActionId: Optional[WrappedID]
    actionId: WrappedID
    origin: int
    rootPrincipal: Principal
    ownerSpireId: str
    runId: str
    subTasks: list[RunningSubTaskData]
    startedAt: str
    completedAt: Optional[str]
    cancellationRequestedAt: Optional[str]
    updatedAt: str
    isTerminal: bool
    staleInSeconds: Optional[int]
    expiresInSeconds: Optional[int]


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


class SecondFactorRequest(LoginRequest):
    """The body of ``POST /api/auth/login/second-factor``: a login with one of the account's recovery codes."""

    code: str


class SettingAction(TypedDict):
    """A button from :attr:`SettingsManifestResponse.actions`, run by ``POST /api/settings/actions/{id}``."""

    id: str
    """eg. ``"smtp.test"`` or ``"templates.sync"``."""
    category: str
    "The :attr:`SettingSpec.category` it sits under."
    subcategory: str
    """The :attr:`SettingSpec.subcategory` the button sits at the end of, eg. ``"steam"`` or ``"api-browser"``.
    - Empty when the button follows the whole `category`."""


class SettingActionResponse(TypedDict):
    """``POST /api/settings/actions/{id}``, what a settings page button did."""

    detail: str
    """An English sentence with the counts, eg. ``"Synced 2 source(s), 0 updated - N templates available."``."""


class SettingCandidate(TypedDict):
    """One value a shard setting can take, from :attr:`ShardSettingCandidatesResponse.candidates`."""

    value: str
    """What to set, eg. ``"[Latest]"``."""
    display: str
    """What the web panel shows, eg. ``"26.3"``."""
    fields: dict[str, str]
    "More about the value, eg. its download `url`."


class SettingsManifestResponse(TypedDict):
    """``GET /api/settings/manifest``, every platform setting with its current value."""

    specs: list[SettingSpec]
    values: SettingValues
    """A setting's `fieldName` to its value. Every value is a string, eg. ``"587"``, ``"true"`` or ``"[]"``."""
    secretHasValue: dict[str, bool]
    "A secret setting's `fieldName` to if it holds a value."
    actions: list[SettingAction]
    unavailable: dict[str, str]
    """A setting that can't be changed, to a translation key saying why, eg. ``"preview.crashReportsLocked"``."""


class SettingSpec(TypedDict):
    """One setting from :attr:`SettingsManifestResponse.specs`.

    Shard settings and templates use the same shape.
    """

    fieldName: str
    """The setting's key in :attr:`SettingsManifestResponse.values`, eg. ``"smtp.host"``.

    A shard field starting with ``$`` is a field AMP keeps for every template, eg. ``"$MaxUsers"``.
    """
    paramFieldName: str
    effectiveKey: str
    "`paramFieldName` when it's set, else `fieldName`."
    required: bool
    hidden: bool
    platform: int
    deployment: int
    conditionSetting: str
    """Another setting's `fieldName` this one depends on, eg. ``"ServerType"``."""
    conditionValue: str
    """The value `conditionSetting` needs for this one to apply, eg. ``"Paper"``."""
    defaultValue: Optional[str]
    """`None` for no default.
    - Always `None` on the platform settings."""
    meta: str
    category: str
    """eg. ``"email"`` or ``"security"``."""
    subcategory: str
    special: str
    displayName: str
    """A translation key for the name, eg. ``"settings.smtp.host.name"``."""
    description: str
    "A translation key, like `displayName`."
    keywords: str
    inputType: str
    """eg. ``"text"``, ``"multiline"``, ``"number"``, ``"quantity"``, ``"checkbox"``, ``"select"``, ``"list"``,
    ``"password"``, ``"credential:Smtp"``, ``"ipbinding"`` (spires), or ``"enum"``, ``"combo"`` and ``"Password"`` (templates)."""
    isSecret: bool
    placeholder: str
    suffix: str
    order: int
    readOnly: bool
    isFlagArgument: bool
    flagValue: str
    includeInCommandLine: bool
    includeInConfigFile: bool
    skipIfEmpty: bool
    enumValues: dict[str, str]
    """A value to its label: a translation key for a ``"select"``, the unit itself for a ``"quantity"``. Often empty."""
    valueSourceId: str
    """Where the candidate values come from, eg. ``"mojang.versions"``. See :meth:`ShardModule.get_shard_setting_candidates`."""
    minValue: Optional[float]
    "`None` for no lower limit."
    maxValue: Optional[float]
    "`None` for no upper limit."
    isHostCap: bool
    multiplier: Optional[float]
    "AMP reads a template's value but doesn't use it yet, and every setting it sends has it `None`."
    multipleOf: Optional[float]
    "`None` for any step."
    maxLength: int
    listValuePrefix: str
    listValueSeparator: str
    excludeFromImport: bool


class SettingsSaveResponse(TypedDict):
    """``POST /api/settings/values`` when the save went through only in part (AMP's `SettingsSaveResult`).

    A full save answers 204 with nothing.
    """

    # TODO: Check against a live capture; typed from AMP's OpenAPI `SettingsSaveResult` alone (#3-51.7, #3-56.2ak).
    # AMP's docs say one comes back when exposure is turned off and the agent refuses to remove ports 80 and 443.
    # Tried on AMP 3.0.2: `networking.exposePanel` turned off answered 204 with no body. A notice needs AMP's own HTTPS
    # front, which Let's Encrypt can't give the test VMs.
    notices: list[CodedErrorResponse]
    "What followed from the change and couldn't be done, each still to put right. The change itself stands."


class SetupAdminRequest(TypedDict):
    """The body of ``POST /api/auth/setup/admin``, the panel's first admin."""

    username: str
    email: str
    password: str


class SetupNetworkResponse(TypedDict):
    """``GET /api/auth/setup/network``, what the first-run setup's network step shows."""

    probe: NetworkProbe
    busExpandable: bool
    "If AMP runs the message bus, so :meth:`SetupModule.expand_setup_network` can open the message bus to other machines."
    busPublic: bool
    "If other machines can reach the message bus already."


class SetupProvisionStatusResponse(TypedDict):
    """``GET /api/auth/setup/database/provision/status``, how far AMP has got setting up its own message bus."""

    step: str
    """``"idle"``, ``"downloading"``, ``"configuring"``, ``"testing"``, ``"done"`` or ``"error"``.
    Only ``"idle"``, ``"downloading"``, ``"testing"`` and ``"done"`` were seen live.
    - It reads ``"testing"`` (`percent` 100) between ``"downloading"`` and ``"done"``.
    - Provisioning took about 5 seconds."""
    percent: int
    """0 to 100, eg. 0 while ``"downloading"`` and 100 at ``"done"``."""
    # TODO: Check `error` and type `failure` once a capture shows a provisioning that failed (#3-56.9).
    # Both were `None` in every capture. The web panel shows `failure` as a coded error, else `error` as text.
    error: Optional[str]
    """Why the provisioning failed as text, when `step` is ``"error"``, else `None`."""
    failure: Any
    """Why the provisioning failed as a coded error, when `step` is ``"error"``, else `None`."""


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
    hostKeyFingerprint: Optional[str]
    "The spire's SSH host key, to check on the first connect, `None` for a shard on another spire than the panel's."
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
    sizeMb: int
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
    sizeMb: int
    uncompressedMb: int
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


class SpireCPU(TypedDict):
    """The raw form of a :class:`SpireProcessor`, from :attr:`SpirePlatform.cpu`."""

    sockets: int
    cores: int
    threads: int
    modelName: str
    vendor: str
    totalCores: int
    totalThreads: int


class SpireEnrollmentAdmission(TypedDict):
    """The machine that used the enrolment's join file, from :attr:`SpireEnrollmentResponse.admission`."""

    fingerprint: str
    """eg. ``"4W26-457D-1PBK"``; the joining machine shows the same one in :attr:`HealthStatusResponse.messageParams`."""
    machineName: str
    sourceAddress: Optional[str]
    """The address and port it came from, eg. ``"192.0.2.1:33002"``, `None` when AMP couldn't ask the message bus."""
    requestedAt: str
    lastSeenAt: str
    expiresAt: str
    approvedAt: Optional[str]
    approvedByName: Optional[str]
    deniedAt: Optional[str]
    deniedByName: Optional[str]
    suspect: bool
    "If another machine presented the same join file, from the web panel's text."
    replayCount: int
    "How many times another machine presented it."
    replayFingerprint: Optional[str]
    "The latest other machine's fingerprint."


class SpireEnrollmentCreatedResponse(TypedDict):
    """``POST /api/spires/enrollments`` (201), a new join file."""

    enrollment: SpireEnrollmentResponse
    joinBlob: str
    "The join file itself, a secret the new machine's setup takes. The enrolment list doesn't send it again."


class SpireEnrollmentHostResponse(TypedDict):
    """One address a new spire could join on, from ``GET /api/spires/enrollments/hosts``."""

    host: str
    kind: str
    """eg. ``"internal"`` or ``"external"`` (the public address)."""
    interfaceName: str
    isPrimary: bool
    suggested: bool
    note: Optional[str]
    """eg. ``"needsForward"`` on the public address."""


class SpireEnrollmentRequest(TypedDict):
    """The body of ``POST /api/spires/enrollments``."""

    label: str
    hosts: list[str]
    expiresInHours: NotRequired[int]
    entryNode: NotRequired[bool]
    publicHost: NotRequired[str]
    """The entry node's public address.
    - AMP ignores it on a standard enrolment."""


class SpireEnrollmentResponse(TypedDict):
    """One join file from ``GET /api/spires/enrollments``, newest first. Approving one answers with it too."""

    id: str
    label: str
    createdByName: str
    createdAt: str
    expiresAt: str
    status: str
    """``"pending"`` (made), ``"awaitingapproval"`` (a machine used it), ``"approved"``, ``"denied"``,
    ``"redeemed"`` (the machine joined), ``"expired"`` or ``"revoked"``."""
    redeemedAt: Optional[str]
    redeemedSpireId: Optional[str]
    """The spire the machine became, once `status` is ``"redeemed"``."""
    revokedAt: Optional[str]
    revokedReason: Optional[str]
    "`None` when the revoke sent no reason."
    role: str
    """``"standard"``, or ``"publicentrynode"`` for a public entry node, which hosts no shards."""
    entryNodeHost: Optional[str]
    """The public address AMP dials for an entry node, eg. ``"203.0.113.10"``, `None` on a standard enrolment."""
    entryNodeState: Optional[str]
    """How AMP's last try to reach the entry node went: ``"waiting"``, ``"unreachable"``, ``"notpasted"``,
    ``"wrongsecret"`` or ``"collected"``. It stays ``"waiting"`` after a revoke."""
    entryNodeStateCode: Optional[str]
    "A translation key with more about `entryNodeState`, when there is more to say."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `EnrollmentDto` alone (#3-56.2z).
    # Every capture has it `None`; an entry node only fills it once AMP has reached the machine.
    entryNodeStateParams: Optional[dict[str, str]]
    "Values for the `entryNodeStateCode` translation."
    entryNodeObservedHost: Optional[str]
    """The address the entry node says it has, when it differs from `entryNodeHost`.
    - `None` until the entry node answers."""
    # TODO: Check against a live capture; typed from AMP's OpenAPI `EnrollmentDto` alone (#3-72.2).
    # The captures all have it `None`, as it needs an entry node that can bind no tunnel port.
    entryNodePortBlocked: Optional[CodedErrorResponse]
    """Why the entry node can't take tunnels, when it could bind no tunnel port.
    - The error's `params` hold the range of UDP ports it tried, as `first` and `last`.
    - `None` while the entry node has a tunnel port."""
    # TODO: Check these two against a live capture; typed from AMP's OpenAPI `EnrollmentDto` alone (#3-56.2at).
    # Every capture has them `None`; they need an entry node AMP has reached.
    tunnelPhase: Optional[str]
    "How far the entry node's tunnel has got, a :attr:`TunnelStatus.phase`, `None` before AMP collects its details."
    tunnelFault: Optional[str]
    """What is wrong at the panel's end, eg. its system agent not running.
    - `None` when nothing is wrong, or the fault is elsewhere."""
    admission: Optional[SpireEnrollmentAdmission]
    "The machine that used the join file, `None` until a machine uses it."


class SpireEnrollmentRevokeRequest(TypedDict):
    """The body of ``DELETE /api/spires/enrollments/{id}``."""

    reason: str


class SpireImportBlockedItem(TypedDict):
    """A server the import can't take, from :attr:`SpireImportPreflightResponse.blocked`."""

    candidatePath: str
    reason: int
    """Why, as a number.
    - 0 when `detail` says why, eg. a port in use.
    - 1 means the folder is outside every import root.
    - Other numbers aren't known."""
    detail: CodedErrorResponse
    """What AMP found that blocks the server, as a code with its English text.
    - eg. ``"import.error.portInUse"`` when a port the server uses is still open, as the server may still be running."""


class SpireImportDiscoveredPort(TypedDict):
    """A port number a scan read from a found server's own config file, from :attr:`SpireImportRecovery.portsDiscovered`."""

    ref: str
    """The template port it belongs to, eg. ``"ServerPort"``."""
    port: int
    configFile: str
    """The file it was read from, eg. ``"server.properties"``."""
    address: str
    """The key in that file, eg. ``"server-port"``."""


class SpireImportEvidence(TypedDict):
    """A clue a scan read a server or a template match from, in :attr:`SpireImportScanServer.evidence` and
    :attr:`SpireImportMatch.evidence`.
    """

    detail: str
    relativePath: str
    weight: int


class SpireImportItem(TypedDict):
    """One server in the body of ``POST /api/spires/{id}/import`` and ``POST /api/spires/{id}/import/preflight``.

    Its keys come from the web panel's code.
    """

    path: str
    "The server's folder, from :meth:`SpireModule.scan_spire_imports`."
    templateSlug: str
    "The template to import it as."
    content: int
    """What to bring across, bit flags as the web panel's code has them: 1 the game's state, 2 its settings, 4 its
    network setup, so 7 is all of it."""


class SpireImportMatch(TypedDict):
    """A template a found server could be imported as, from :attr:`SpireImportScanServer.matches`."""

    templateSlug: str
    displayName: str
    confidence: int
    """How sure AMP is, as a number.
    - 1 is weak, in the web panel's names."""
    evidence: list[SpireImportEvidence]


class SpireImportPreflightResponse(TypedDict):
    """``POST /api/spires/{id}/import/preflight``, if the servers can be imported, before :meth:`SpireModule.import_spire_servers`."""

    ready: list[SpireImportReadyItem]
    blocked: list[SpireImportBlockedItem]
    requiredBytes: int
    availableBytes: int
    batchBlock: int
    """What stops the whole batch, the web panel's numbers: 0 nothing, 1 the licence's shard limit, 2 not enough space,
    3 the datastore's soft limit, 4 nothing importable."""
    shortfallBytes: int
    licenceHeadroom: Optional[int]
    "How many more shards the licence allows, `None` with no limit."
    sizesAreUnderstated: bool
    links: int
    canProceed: bool


class SpireImportReadyItem(TypedDict):
    """A server the import can take, from :attr:`SpireImportPreflightResponse.ready`."""

    candidatePath: str
    size: SpireImportSize
    exists: bool
    # TODO: Check these against a live capture; typed from AMP 3.0.2's OpenAPI `PreflightCandidate` alone (#3-53, #3-65).
    # As of AMP 3.0.1 a running server, and a folder imported before, both still left them empty.
    # Tried on AMP 3.0.2: a listener on the folder's port moved the folder to `blocked` with `import.error.portInUse`,
    # and `liveness` stayed empty. A preflight after the folder's import, with the shard still there, left
    # `alreadyImportedAs` `None`.
    liveness: list[CodedErrorResponse]
    """Signs the server is still running, each a code with its English text naming what was found.
    - Empty when AMP found no such signs."""
    unavailable: Optional[CodedErrorResponse]
    """Why AMP couldn't read the folder at all, eg. the system agent that reads it declined or didn't answer.
    - `None` when AMP could read the folder."""
    alreadyImportedAs: Optional[str]
    "The name of the shard already made from this folder, `None` when there's none."


class SpireImportRecovery(TypedDict):
    """What an import of a found server could bring back, from :attr:`SpireImportScanServer.recovery`."""

    available: int
    "The parts that can be brought back, the same bit flags as :attr:`SpireImportItem.content`."
    settingsRecovered: int
    "How many settings were read from the server's own config files."
    portsDiscovered: list[SpireImportDiscoveredPort]
    "The ports read from the server's config files."
    portsNotDiscovered: list[str]
    """The template's port names nothing on disk gave, eg. ``"Voice"``. Those ports get new numbers."""
    primaryPortRecovered: bool
    "If the port players connect to was kept."
    settings: int
    defaultSelection: int
    "What the import takes unless told otherwise, the same bit flags as :attr:`SpireImportItem.content`: all of `available`."
    hasCaveats: bool


class SpireImportRequest(TypedDict):
    """The body of ``POST /api/spires/{id}/import`` and ``POST /api/spires/{id}/import/preflight``."""

    items: list[SpireImportItem]
    enterOtherVolumes: bool


class SpireImportResponse(TypedDict):
    """``POST /api/spires/{id}/import`` (202): the import runs as a ``"ServerImport"`` running task."""

    taskId: str


class SpireImportScanRequest(TypedDict):
    """The body of ``POST /api/spires/{id}/import/scan``."""

    roots: list[str]
    automatic: NotRequired[bool]


class SpireImportScanResponse(TypedDict):
    """``POST /api/spires/{id}/import/scan``, game servers from other panels that could be imported."""

    servers: list[SpireImportScanServer]
    unreadable: list[SpireImportUnreadable]
    "Folders AMP couldn't look in, eg. one outside every import root."
    truncatedRoots: list[str]
    "The roots where a cap stopped the scan, eg. a root holding a server folder nine folders down."
    timedOut: bool


class SpireImportScanServer(TypedDict):
    """A game server a scan found, from :attr:`SpireImportScanResponse.servers`."""

    path: str
    rootPath: str
    source: int
    """Where AMP found it, the web panel's numbers: eg. 0 a folder named by hand, 8 LinuxGSM."""
    matches: list[SpireImportMatch]
    evidence: list[SpireImportEvidence]
    suggestedName: Optional[str]
    "`None` when no template matches the server. `matches` is empty then."
    installedVersion: Optional[str]
    installedVersionIsBuildId: bool
    recovery: Optional[SpireImportRecovery]
    "`None` when no template matches the server. `matches` is empty then."
    listingTruncated: bool
    links: int
    unmatchedSteamAppIds: list[str]
    "Steam apps found that no template covers, each app's ID as a string."
    # TODO: Check these two against a live capture; typed from AMP's OpenAPI `DiscoveredServer` alone (#3-53, #3-56.2ar).
    # As of AMP 3.0.0 a folder imported before still left them empty.
    # Tried on AMP 3.0.2: a scan after the folder's import, with the shard still there, left both `None`.
    alreadyImportedShardId: Optional[str]
    "The shard already made from this folder, `None` when there's none."
    alreadyImportedAs: Optional[str]
    "That shard's name."


class SpireImportSize(TypedDict):
    """A found server's size, from :attr:`SpireImportReadyItem.size`."""

    bytes: int
    files: int
    truncated: bool
    links: int
    isUnderstated: bool
    # TODO: Check against a live capture; typed from AMP's OpenAPI `CandidateSize` alone (#3-53, #3-56.2ar).
    # Every capture has it empty.
    # Tried on AMP 3.0.2: every preflight left it empty, a folder holding a root-only file among them. It needs a
    # folder the system agent can't read, eg. a FUSE mount.
    unreadableDirectories: list[str]
    "Folders that couldn't be read, so their files aren't counted."


class SpireImportUnreadable(TypedDict):
    """A folder a scan couldn't look in, from :attr:`SpireImportScanResponse.unreadable`."""

    path: str
    code: str
    """eg. ``"discovery.error.accessDenied"``."""
    message: str


class SpireIPAddress(TypedDict):
    """The raw form of a :class:`SpireAddress`, one of the spire's addresses, from :attr:`SpirePlatform.reportedIps`."""

    address: str
    isV6: bool
    isInternal: bool
    isDhcp: Optional[bool]
    isPrimary: bool
    isTunnel: bool
    interfaceName: str


class SpireIPOptionResponse(SpireIPAddress):
    """One address a shard can bind to, from ``GET /api/spires/{id}/ip-options``."""

    role: str
    """eg. ``"all"`` (``"0.0.0.0"`` or ``"::"``), ``"localhost"`` (``"127.0.0.1"`` or ``"::1"``), ``"address"`` or
    ``"auto"`` (``"@auto-pool"``)."""


class SpireJavaRuntime(TypedDict):
    """The raw form of a :class:`SpireJava`, a Java for a game that isn't in a container, from :attr:`SpirePlatform.installedJava`."""

    path: str
    """The Java program, the value a setting takes, eg. ``"/usr/lib/jvm/java-21-openjdk-amd64/bin/java"``, or
    ``"$PATH/java"`` for whichever Java the machine finds at launch."""
    majorVersion: int
    "eg. 21; 0 when AMP couldn't tell."
    vendor: str
    """eg. ``"OpenJDK"`` or ``"Adoptium"``, empty when AMP couldn't tell."""
    kind: str
    """``"JDK"`` or ``"JRE"``, empty when AMP couldn't tell. A JRE package can read ``"JDK"``."""
    name: str
    """The install folder's name, eg. ``"java-21-openjdk-amd64"``."""
    isDefault: bool
    "If it's the Java the machine's PATH finds."
    isSystemDefault: bool
    """If it's the ``"$PATH/java"`` entry or not.
    - `False` for a fixed install."""
    inUsualDirectory: bool
    """If the Java is in one of the folders AMP searches on every machine, eg. ``/usr/lib/jvm``.
    - `False` for a Java found only through the machine's `JAVA_HOME` or `PATH`, and for the ``"$PATH/java"`` entry.
    - A shard's agent searches the same folders, so only a Java in one of these folders is sure to be found when a
      shard picks a Java by its major version."""


class SpirePlatform(TypedDict):
    """The raw form of a :class:`SpireMachine`, the machine a spire runs on, from :attr:`SpireStatusData.platform`."""

    os: int
    "eg. 2 on Ubuntu."
    architecture: int
    "eg. 1 on x86_64."
    osName: str
    hardwareName: str
    hostname: str
    cpu: SpireCPU
    installedRamMb: int
    virtualization: int
    "eg. 5 on a QEMU/KVM VM."
    reportedIps: list[SpireIPAddress]
    installedJava: list[SpireJavaRuntime]
    "Empty with no Java installed."
    externalIp: str
    "The address the internet sees the machine as, empty when AMP couldn't find it."
    reachability: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` (needs a port forward) or ``"Cgnat"`` (only a tunnel works)."""
    freeDiskMb: int
    totalDiskMb: int
    freeRamMb: int
    loadAvgPercent: int
    reportedAt: str


class SpirePortResponse(TypedDict):
    """One port a shard uses on a spire, from ``GET /api/spires/{id}/ports``."""

    port: int
    "The port, the first of the block for a port with a `range` over 1."
    range: int
    "How many ports in a row from `port` the shard holds, 1 for a single port."
    protocol: str
    """eg. ``"TCP"`` or ``"UDP"``."""
    ref: str
    """The port's name in the template, eg. ``"ServerPort"``."""
    name: str
    shardId: str
    """All zeros for a shard the logged in user can't view.
    - That port's `ref`, `name` and `shardName` are empty too."""
    shardName: str
    ipBinding: str
    running: bool
    listening: bool
    conflict: bool


class SpirePresenceData(TypedDict):
    """The raw form of a :class:`SpirePresence`, from the spire hub's `SpirePresence` event and ``GET /api/spires/roster``."""

    spire: SpireResponse
    online: bool
    lastSeen: Optional[str]
    version: Optional[str]
    behind: bool
    installationVersion: str
    lastSeenAgeSeconds: Optional[float]


class SpireResponse(TypedDict):
    """One spire, AMP 3's name for an ADS or Target, from ``GET /api/spires``."""

    id: str
    tenantId: str
    """eg. ``"_root"``."""
    displayName: str
    """The enrolment's `label` on a spire that joined."""
    description: str
    """eg. ``"Enrolled machine."`` on a spire that joined."""
    isLocal: bool
    """If it's the machine that answered the call. A spire that joined serves the whole panel API too, so the same
    spire reads `True` from itself and `False` from the others."""
    platform: int
    "eg. 2 on Ubuntu, the same number as :attr:`SpireMachine.os`."
    architecture: int
    tags: list[str]
    ipPool: list[str]
    natsPrefix: str
    allocatablePortRange: str
    """eg. ``"1024:65535"``."""
    acceptsDeployments: bool
    maxShards: int
    defaultContainerMode: str
    """One of ``"Native"``, ``"Docker"`` or ``"Podman"``, as the spire settings offer."""
    defaultContainerModeChosen: bool
    preferredContainerMode: str
    defaultShardIpBinding: str
    createdAt: str
    panelPort: int
    busPort: int
    "eg. 4222 on the panel's own spire, and 0 on one that joined."
    identityPublicKey: str
    role: int
    publicHost: str
    sftpEnabled: bool
    sftpPort: int
    sftpBindAddress: str
    sftpHoneypot: bool
    sftpIdleTimeoutSeconds: int
    sftpMaxSessionsPerUser: int
    shardSigningKeyPublic: str
    "Empty on the panel's own spire, set on one that joined."
    busUserPublicKey: str
    "Empty on the panel's own spire, set on one that joined."
    captureAgentOutput: bool
    logProcessLaunches: bool
    isPubliclyRoutable: bool
    isPublicEntryNode: bool
    canHostShards: bool
    runsSftp: bool
    """If the spire runs its SFTP server, holds its port and opens the port in its firewall.
    - It's `True` when `sftpEnabled` is set and the spire can host shards, as SFTP serves only shard files."""
    acceptsNewShards: bool


class SpireStartupEntry(TypedDict):
    """One shard in the list :meth:`SpireModule.set_spire_startup` sends."""

    shardId: str
    startOnBoot: bool


class SpireStartupResponse(TypedDict):
    """One shard in a spire's start order, from ``GET /api/spires/{id}/startup``."""

    shardId: str
    shardName: str
    startOnBoot: bool
    order: int
    "A new shard has 100. Saving sets each shard sent to its place in the list sent."


class SpireStatusData(TypedDict):
    """The raw form of a :class:`SpireStatus`, from the spire hub's `SpireState` event and ``GET /api/spires/{id}/state``."""

    spireId: str
    online: bool
    lastHeartbeat: str
    shardCount: int
    cpuUsagePercent: float
    memoryUsedMb: int
    memoryTotalMb: int
    networkInKBps: float
    networkOutKBps: float
    diskActivePercent: Optional[float]
    busLatencyMs: float
    platform: Optional[SpirePlatform]
    reportAgeSeconds: Optional[float]
    reportStale: bool


class SpireStorageResponse(TypedDict):
    """``PUT /api/spires/{id}/usage/interval``, a spire's storage settings. Reading the interval gives only `minutes`."""

    spireId: str
    tenantId: str
    datastores: list[DatastoreResponse]
    backupDatastoreId: Optional[str]
    "Where the spire stores new backups, see :meth:`SpireModule.get_spire_backup_place`."
    usageScanIntervalMinutes: int
    resolvedUsageScanInterval: str
    """The same interval as a time span, eg. ``"00:10:00"``."""
    updatedAt: str
    updatedByUserId: str


class SpireUsageIntervalResponse(TypedDict):
    """``GET /api/spires/{id}/usage/interval``, how often a spire measures its disk use."""

    minutes: int


class SpireUsageResponse(TypedDict):
    """``GET /api/spires/{id}/usage``, a spire's disk use per datastore from its last scan."""

    hiddenExpiredShards: int
    """How many deleted shards past their keeping time the :attr:`DatastoreUsage.shards` lists leave out, as the logged in
    user can't view them.
    - :meth:`SpireModule.purge_spire_expired_shards` purges them too."""
    hiddenDeleted: list[HiddenDeletedShards]
    """For each datastore with any, the deleted shards the :attr:`DatastoreUsage.shards` lists leave out, as the logged in
    user can't view them.
    - :meth:`SpireModule.purge_spire_deleted_shards` purges them too."""
    spireId: str
    scannedAt: str
    datastores: list[DatastoreUsage]


class SSHKeyRequest(TypedDict):
    """The body of ``POST /api/profile/sshkeys``."""

    key: str
    label: Optional[str]
    expiresAt: Optional[str]


class SSHKeyResponse(TypedDict):
    """One of the logged in user's SFTP keys, from ``GET /api/profile/sshkeys``.

    Adding a key answers with an :class:`SSHKeyResponse` too.
    """

    id: str
    label: str
    keyType: str
    """eg. ``"ssh-ed25519"``."""
    fingerprint: str
    """eg. ``"SHA256:MDGpHMbb3VwX0o1eKeHlX3rRfBMWpZmlRlINSshWK28"``."""
    bits: int
    addedAt: str
    lastUsedAt: Optional[str]
    expiresAt: Optional[str]


class SystemBusResponse(TypedDict):
    """``GET /api/system/bus``, the message bus spires talk to the panel over."""

    managed: bool
    "If AMP runs the bus itself."
    isPublic: bool
    """If other machines can reach the bus.
    - A new spire can only join once the bus is public."""
    joinInfo: BusJoinInfo
    # TODO: Check against a live capture; typed from AMP's OpenAPI `BusInfo` alone (#3-56.2at).
    # Every capture is of a bus AMP runs, which leaves it empty.
    servers: list[str]
    "The bus's addresses, on a bus AMP doesn't run (`managed` False)."
    entryNodeBootstrapPort: int
    "The TCP port a public entry node serves its bootstrap on, which the entry node's firewall has to open, eg. 8444."
    tunnelPortFirst: int
    "The first UDP port a tunnel's front may listen on, eg. 51820."
    tunnelPortLast: int
    "The last UDP port a tunnel's front may listen on, eg. 52075."


class TaskResponse(TypedDict):
    """``GET /api/tasks/{tenant_id}/{task_id}``, AMP's own record of a task and its steps.

    The shape differs from a :class:`RunningTask`:

    - It has no `state`, `name`, message or `progressPercent`.
    - It has each step.
    - It stays after the task leaves the running list.
    """

    id: str
    tenantId: str
    ownerSpireId: str
    runId: str
    type: str
    """eg. ``"ApplicationUpdate"``."""
    displayName: str
    """eg. ``"Update my-shard"``."""
    targetType: str
    """eg. ``"Shard"``."""
    targetId: str
    principal: Principal
    visibility: int
    correlationId: WrappedID
    causationActionId: WrappedID
    actionId: WrappedID
    origin: int
    rootPrincipal: Principal
    status: int
    """AMP's numbers, as seen live: 0 not started yet, 1 running, 2 succeeded, 3 failed, 4 cancel asked for (not
    finished)."""
    steps: list[TaskStep]
    currentStep: Optional[TaskStep]
    "The step running now, `None` once finished."
    createdAt: str
    startedAt: Optional[str]
    "`None` until it starts."
    completedAt: Optional[str]
    "`None` until it finishes."
    cancellationRequestedAt: Optional[str]
    """When :meth:`TaskModule.cancel_task` was sent, `None` when it wasn't.
    - Set even when the task finished anyway."""
    isTerminal: bool
    "If the task has finished."


class TaskStep(TypedDict):
    """One step of a task, from :attr:`TaskResponse.steps`, eg. one of an update's download steps."""

    id: str
    index: int
    "From 0."
    handlerType: str
    """What the step does, eg. ``"FetchURL"``, ``"Executable"`` or ``"CreateDirectory"``."""
    displayName: str
    """eg. ``"Server Download"``."""
    status: int
    "AMP's numbers, as seen live: 0 not started, 1 running, 2 succeeded, 3 failed, 4 skipped (after a failed step)."
    # TODO: Type `spanId`, `input`, `output`, `children` and `stackTrace` once a capture shows them filled in (#3-56.4c).
    # Every capture has them `None`, and `children` empty; AMP's OpenAPI gives this reply no shape.
    spanId: Optional[Any]
    input: Optional[Any]
    output: Optional[Any]
    progress: Optional[TaskStepProgress]
    "`None` until the step reports any."
    children: list[Any]
    startedAt: Optional[str]
    completedAt: Optional[str]
    errorMessage: Optional[str]
    """A translation key on a failed step, eg. ``"tasks.error.stepFailed"``."""
    stackTrace: Optional[Any]
    duration: Optional[str]
    """A time span, eg. ``"00:00:00.8139796"``, `None` while the step runs and on a step that never started."""


class TaskStepProgress(TypedDict):
    """How far a step has got, from :attr:`TaskStep.progress`."""

    percent: int
    "How far the whole task has got."
    message: str
    """eg. ``"Server Files Copy"`` or ``"Update complete"``."""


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


# The claims `Session` reads from a token. We use the functional form, as the keys aren't names.
TokenClaims = TypedDict(
    "TokenClaims",
    {
        "amp:scope": str,
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier": str,
        "sid": str,
    },
    total=False,
)


class TokenResponse(TypedDict):
    """A new session token, from a login, `renew`, ``change-expired-password`` or the first-run admin setup.

    The token is a JWT sent back as ``Authorization: Bearer <token>``.
    It lasts 8 hours, or 28 days when the login asked for `rememberMe`.
    """

    token: str
    expiration: str
    "ISO 8601 in UTC, eg. ``2026-01-01T12:00:00.000000Z``."


class TunnelEnd(TypedDict):
    """One spire at an end of a tunnel, from :attr:`TunnelResponse.front` and :attr:`TunnelResponse.back`."""

    spireId: str
    spireName: str
    keyPublished: bool
    agentInstalled: bool
    """If the spire's tunnel agent is in place.
    - `False` until AMP puts the agent there by itself on first use."""
    agentReachable: bool
    agentError: Optional[str]
    """eg. ``"The file does not exist."`` while `agentInstalled` is `False`."""


class TunnelFrontHost(SpireEnrollmentHostResponse):
    """One address a tunnel front is reached on, from :attr:`TunnelFrontResponse.hosts`, shaped like an enrolment host."""


class TunnelFrontResponse(TypedDict):
    """One spire that can front a tunnel, from ``GET /api/networking/tunnel-fronts``.

    A spire is listed once its ``"spire.publicHost"`` setting is set.
    """

    spireId: str
    displayName: str
    declaredHost: str
    """The spire's ``"spire.publicHost"``, eg. ``"amp.example.com"``."""
    hosts: list[TunnelFrontHost]
    "The declared host, the spire's network address and its public one."


class TunnelResponse(TypedDict):
    """One WireGuard tunnel between two spires, from ``GET /api/networking/tunnels``.

    AMP makes a tunnel on demand for a publication or a gateway through another spire, and removes the tunnel some
    seconds after the last publication or gateway using it goes.
    """

    id: str
    frontSpireId: str
    backSpireId: str
    "The spire the shard runs on."
    slot: int
    frontEndpointHost: str
    """The front spire's ``"spire.publicHost"``."""
    interfaceName: str
    """eg. ``"amp-4e992d89"``, from the tunnel's `id`."""
    listenPort: int
    "eg. 51820."
    frontAddress: str
    """The front's address on the tunnel, eg. ``"10.83.0.1"``."""
    backAddress: str
    """The back's address on the tunnel, eg. ``"10.83.0.2"``."""
    front: TunnelEnd
    back: TunnelEnd
    status: Optional[TunnelStatus]
    "`None` when it's new."
    createdAt: str
    permanentForEntryNode: bool


class TunnelStatus(TypedDict):
    """A tunnel's state, from :attr:`TunnelResponse.status`."""

    tunnelId: str
    up: bool
    rttMs: float
    """The round trip over the tunnel, eg. 1.5.
    - 0 while the tunnel is down."""
    lastProbeAt: str
    phase: str
    """One of ``"Provisioning"``, ``"AgentRejected"``, ``"AgentUnreachable"``, ``"Connecting"``, ``"Up"``,
    ``"Degraded"`` or ``"Releasing"``, as the web panel's code knows them."""
    faultSpireId: Optional[str]
    "The spire at fault, with `error` saying why."
    error: Optional[str]


# TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateRolledBackDto` alone (#3-47.8, #3-56.2g).
# Every capture has `rolledBack` `None`: no update has failed on the test VMs.
class UpdateRolledBack(TypedDict):
    """An update this machine tried and AMP's supervisor (``amp3-host``) took back, from :attr:`UpdateStatusResponse.rolledBack`."""

    version: str
    "The version that was taken back."
    kind: str
    """Why: ``"crash-loop"``, ``"never-ready"``, ``"revert"``, ``"payload"``, or empty when the record doesn't say."""
    atUtc: str
    reason: str
    "The reason as the supervisor logged it."


class UpdateSpireBehind(TypedDict):
    """A spire on an older AMP than the rest, from :attr:`UpdateStatusResponse.spiresBehind`, see :meth:`SpireModule.apply_spire_update`."""

    spireId: str
    name: str
    version: Optional[str]
    "The AMP version it reports, `None` when it's unknown."
    online: bool
    "If it can be told to update now."
    rolledBackFrom: Optional[str]
    "A newer version it tried and took back, `None` when it reports none."
    rolledBackKind: Optional[str]
    "Why, an :attr:`UpdateRolledBack.kind`; `None` when it's unknown."


class UpdateStatusResponse(TypedDict):
    """``GET /api/updates/check``, the panel's AMP version against the latest one. ``PUT /api/updates/stream`` answers with it too."""

    currentVersion: str
    stream: str
    """eg. ``"Mainline"`` or ``"Preview"``."""
    availableStreams: list[str]
    """eg. ``["Mainline", "Preview"]``."""
    latestVersion: str
    "Empty on a stream with no build yet."
    updateAvailable: bool
    mandatory: bool
    "If the current version is below the stream's lowest, so the update is forced."
    codename: str
    """eg. ``"Neptune"``."""
    releaseNotesUrl: str
    supervised: bool
    "If AMP runs under its supervisor (``amp3-host``), which an update needs."
    canApply: bool
    "If the panel can update itself."
    canChangeStream: bool
    note: Optional[str]
    """A translation key, eg. ``"updates.error.streamMissing"`` on a stream with no build yet."""
    installationVersion: str
    "The highest version any spire reports."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateStatusDto` alone (#3-47.8, #3-56.2ao).
    # Every capture has it empty.
    spiresBehind: list[UpdateSpireBehind]
    "The spires on an older version than `installationVersion`, each updated separately."
    canUpdateSpires: bool
    packageManaged: bool
    "If the machine's package manager updates AMP, so nothing here can."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateStatusDto` alone (#3-47.8, #3-56.2g).
    # Every capture has it `None`.
    rolledBack: Optional[UpdateRolledBack]
    "The update this machine last took back, `None` when there's none."
    systemAgentHold: Optional[UpdateSystemAgentHold]
    """The offered version, when AMP holds it back until the machine's system agent is updated.
    - `None` when no version is held back.
    - Its `installerUrl` is the version's installer, which updates the system agent."""


# TODO: Check against a live capture; typed from AMP 3.0.2's OpenAPI `SystemAgentHoldDto` alone (#3-65).
# Every capture has `systemAgentHold` `None`, as no update was held back on the test VMs.
class UpdateSystemAgentHold(TypedDict):
    """A version AMP holds back until the system agent is updated, from :attr:`UpdateStatusResponse.systemAgentHold`."""

    version: str
    "The version held back."
    requiredContract: int
    "The system agent's launch contract the version needs."
    reportedContract: int
    "The launch contract the machine's system agent reports, see :attr:`FirewallStatus.launchContract`."
    installerUrl: Optional[str]
    "Where to download the version's installer for the machine's system, `None` when the release lists no installer."


class UserCreateRequest(TypedDict):
    """The body of ``POST /api/users``."""

    userName: str
    password: str
    displayName: Optional[str]
    email: Optional[str]
    roleIds: list[str]
    passwordExpires: bool
    requirePasswordChange: bool


class UserResponse(TypedDict):
    """One user from ``GET /api/users``.

    Getting, creating or updating a user answers with a :class:`UserResponse` too.
    """

    id: str
    userName: str
    displayName: Optional[str]
    email: Optional[str]
    "`None` when the user has no email address. AMP doesn't check that the value is an email address."
    roleIds: list[str]
    "A deleted role's ID stays here."
    isAdmin: bool
    suspended: bool
    passwordExpires: bool
    requirePasswordChange: bool
    createdAt: Optional[str]
    "`None` when AMP didn't record when the user was made."
    lastLoginAt: Optional[str]


class UserUpdateRequest(TypedDict):
    """The body of ``PUT /api/users/{id}``. A key left out keeps the user's value."""

    displayName: NotRequired[str]
    email: NotRequired[str]
    roleIds: NotRequired[list[str]]
    suspended: NotRequired[bool]
    passwordExpires: NotRequired[bool]
    requirePasswordChange: NotRequired[bool]


class ValidationErrorResponse(TypedDict):
    """A list of refusals, eg. the 400 for a password the policy rejects."""

    errors: list[str]


class WrappedID(TypedDict):
    """An ID AMP sends inside an object, eg. a running task's `correlationId`."""

    value: str


# A credential's `kind`.
CredentialKind = Literal["SteamCmd", "Smtp", "DiscordWebhook", "ApiKey"]
# Who may use a credential.
CredentialVisibility = Literal["Private", "Public"]
LoginResponse = Union[TokenResponse, PasswordChangeRequiredResponse, PasskeyRequiredResponse]
# A custom port's protocol; "Both" is TCP and UDP.
PortProtocol = Literal["TCP", "UDP", "Both"]
# A query string; a list value repeats its key, so {"shard": ["a", "b"]} is sent as shard=a&shard=b.
# A `bool` is sent as "true" or "false".
QueryParameters = Mapping[str, Union[bool, str, int, Sequence[str]]]
# A settings change: each setting's `fieldName`, from its settings manifest, to the new value as a string.
SettingValues = dict[str, str]
