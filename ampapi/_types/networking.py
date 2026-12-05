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

from .spires import SpireEnrollmentHostResponse

__all__: tuple[str, ...] = (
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
    "NetworkAdvisory",
    "NetworkStatusData",
    "PrivateNetworkMember",
    "PrivateNetworkPath",
    "PrivateNetworkResponse",
    "PrivateNetworkSpireStatus",
    "PublicationRequest",
    "PublicationResponse",
    "PublicationStatus",
    "PublicationUpdateRequest",
    "TunnelEnd",
    "TunnelFrontHost",
    "TunnelFrontResponse",
    "TunnelResponse",
    "TunnelStatus",
)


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


class NetworkAdvisory(TypedDict):
    """A warning from AMP's system agent about the host, from :attr:`FirewallStatus.advisories`."""

    code: str
    """A dotted translation key, eg. ``"networking.agent.advisory.nftablesOtherTables"``."""
    params: dict[str, str]
    """Values for the `code` translation, eg. ``{"tables": "inet amp3pn"}``."""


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
