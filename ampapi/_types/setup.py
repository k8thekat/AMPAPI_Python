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

from typing import Any, Optional, TypedDict

__all__: tuple[str, ...] = (
    "NetworkProbe",
    "SetupAdminRequest",
    "SetupNetworkResponse",
    "SetupProvisionStatusResponse",
)


class NetworkProbe(TypedDict):
    """How the panel's machine reaches the internet, from :attr:`SetupNetworkResponse.probe`."""

    type: str
    """``"Unknown"``, ``"Direct"``, ``"Nat"`` or ``"Cgnat"``. AMP's docs say game servers behind ``"Nat"`` need a port
    forward, and game servers behind ``"Cgnat"`` need a tunnel."""
    internalIp: Optional[str]
    "The machine's network address, `None` when AMP couldn't work the address out."
    externalIp: Optional[str]
    "The machine's public address, `None` when AMP couldn't work the address out."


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
