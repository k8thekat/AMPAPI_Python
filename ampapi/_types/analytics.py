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

from typing import Optional, TypedDict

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
