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
from .common import CodedErrorResponse  # noqa: TC001
from .shards import ShardUsage  # noqa: TC001

__all__: tuple[str, ...] = (
    "BackupPlaceResponse",
    "DatastoreRequest",
    "DatastoreResponse",
    "DatastoreUsage",
    "DeletedShardPurgeResponse",
    "HiddenDeletedShards",
    "PortClaimFreePorts",
    "PortClaimResponse",
    "PortClaimsResponse",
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
)


class BackupPlaceResponse(TypedDict):
    """The datastore a spire stores new backups on, from ``GET /api/spires/{id}/backup-place``.

    :meth:`SpireModule.set_spire_backup_place` answers with the datastore as AMP saved it.
    """

    datastoreId: Optional[str]
    """The datastore that holds new backups, `None` to store each shard's backups on the shard's own datastore."""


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
    totalUsedBytes: int
    """The disk space all the folders in the datastore take, in bytes.
    - Each folder is counted, a shard's or an orphan's alike, as `shards` lists them."""
    driveFreeBytes: int
    "The free space on the drive the datastore's folder is on, in bytes."
    driveTotalBytes: int
    "The size of the drive the datastore's folder is on, in bytes."
    shards: list[ShardUsage]
    # TODO: Check against a live capture; typed from AMP 3.0.2's OpenAPI `DatastoreUsage` alone (#3-65).
    # Every capture has it `None`: no system agent has refused a datastore on the test VMs.
    agentRefusal: Optional[str]
    """Why the spire's system agent refuses the datastore, as a code, `None` while the agent doesn't refuse it."""


class DeletedShardPurgeResponse(TypedDict):
    """A purge of deleted shards, from ``POST /api/spires/{id}/purge-expired-shards`` and ``.../purge-deleted-shards``."""

    purging: int
    "How many shards the spire started purging, 0 when there's no shard to purge."


# TODO: Check against a live capture. Typed from AMP 3.0.5's OpenAPI `HiddenDeletedShards` alone (#3-75, #3-84).
# It needs a deleted shard the logged in user can't view. The captures were all read as the admin, with `hiddenDeleted` empty.
class HiddenDeletedShards(TypedDict):
    """The deleted shards of one datastore the logged in user can't view, from :attr:`SpireUsageResponse.hiddenDeleted`."""

    datastoreId: str
    count: int
    sizeBytes: int
    "The disk space the shards take, in bytes as the spire's usage scan measures it."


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
    """``"Both"``, ``"TCP"`` or ``"UDP"``."""
    ref: str
    """The port's name in the template, eg. ``"ServerPort"``."""
    name: str
    """A translation key for a template's port, eg. ``"port.ServerPort.name"``.
    - `ref` has the template's name for the port."""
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
