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

from typing import Literal, NotRequired, Optional, TypedDict

__all__: tuple[str, ...] = (
    "CredentialKind",
    "CredentialRequest",
    "CredentialResponse",
    "CredentialVisibility",
)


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


# A credential's `kind`.
CredentialKind = Literal["SteamCmd", "Smtp", "DiscordWebhook", "ApiKey"]
# Who may use a credential.
CredentialVisibility = Literal["Private", "Public"]
