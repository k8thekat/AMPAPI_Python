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
    "BusExpandResponse",
    "BusFirewallOutcome",
    "BusJoinInfo",
    "MessageBusService",
    "MessageBusStatsResponse",
    "SystemBusResponse",
)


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
