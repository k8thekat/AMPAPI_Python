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
from typing import Any, Optional, TypedDict, Union

__all__: tuple[str, ...] = (
    "CodedErrorResponse",
    "MessageErrorResponse",
    "Principal",
    "ProblemDetailsResponse",
    "QueryParameters",
    "ReasonErrorResponse",
    "ValidationErrorResponse",
    "WrappedID",
)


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


class MessageErrorResponse(TypedDict):
    """The body of the 401 for a refused ``POST /api/auth/login``.

    The text is the same for a wrong password or an unknown user.
    """

    message: str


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
    accessTokenId: Optional[str]
    """The ID of the access token the action came through, `None` for an action not taken by token.
    - The actor is still `userId`, the account the token acts as."""
    accessTokenName: Optional[str]
    "The access token's name when the action was taken, `None` for an action not taken by token."
    accessTokenMintedBy: Optional[str]
    "The ID of the user who made the access token, `None` for an action not taken by token."
    accessTokenMintedByName: Optional[str]
    """The username of the user who made the access token, as it was when the token was made.
    - `None` for an action not taken by token."""
    serviceAccount: bool
    """If `userId` was a service account when the action was taken or not.
    - A service account's action over SFTP with an SSH key carries no access token, so only `serviceAccount` shows
      the action was a service account's."""


class ProblemDetailsResponse(TypedDict):
    """ASP.NET's validation error body (RFC 9110), eg. the 400 for a ``POST /api/auth/login`` with no username."""

    type: str
    title: str
    status: int
    errors: dict[str, list[str]]
    """The field name, as AMP spells it (``"Username"``), to its errors."""
    traceId: str


class ReasonErrorResponse(TypedDict):
    """The 401 body of a refused ``POST /api/auth/login/second-factor``, eg. a wrong or already used recovery code."""

    message: str
    reason: str
    """A dotted translation key, eg. ``"auth.login.recoveryCodeRejected"``. Other errors send the key as `code`."""


class ValidationErrorResponse(TypedDict):
    """A list of refusals, eg. the 400 for a password the policy rejects."""

    errors: list[str]


class WrappedID(TypedDict):
    """An ID AMP sends inside an object, eg. a running task's `correlationId`."""

    value: str


# A query string; a list value repeats its key, so {"shard": ["a", "b"]} is sent as shard=a&shard=b.
# A `bool` is sent as "true" or "false".
QueryParameters = Mapping[str, Union[bool, str, int, Sequence[str]]]
