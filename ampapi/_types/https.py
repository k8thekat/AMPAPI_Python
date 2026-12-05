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
    "HTTPSCheck",
    "HTTPSCheckResponse",
    "HTTPSSetupStatusResponse",
    "HTTPSStateResponse",
)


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
