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

# `typing.get_type_hints` reads `Mapping` at run time, so it can't sit under `TYPE_CHECKING`.
from collections.abc import Mapping  # noqa: TC003
from typing import Any, Literal, Optional, TypedDict, Union

__all__: tuple[str, ...] = (
    "CapabilitiesResponse",
    "ExpiredPasswordRequest",
    "HubTokenResponse",
    "LoginRequest",
    "LoginResponse",
    "PasskeyFlowResponse",
    "PasskeyLoginRequest",
    "PasskeyRegisterRequest",
    "PasskeyRegisteredResponse",
    "PasskeyRequiredResponse",
    "PasskeyResponse",
    "PasswordChangeRequiredResponse",
    "PasswordPolicyResponse",
    "RecoveryCodesResponse",
    "RecoveryCodesStatusResponse",
    "SecondFactorRequest",
    "TokenClaims",
    "TokenResponse",
)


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


class ExpiredPasswordRequest(TypedDict):
    """The body of ``POST /api/auth/change-expired-password``."""

    username: str
    currentPassword: str
    newPassword: str


class HubTokenResponse(TypedDict):
    """``POST /api/auth/hub-token``, a short lived token for the SignalR hub (about 60 seconds)."""

    token: str
    expiresAt: str


class LoginRequest(TypedDict):
    """The body of ``POST /api/auth/login``."""

    username: str
    password: str
    rememberMe: bool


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


class PasswordPolicyResponse(TypedDict):
    """``GET /api/auth/password-policy``, which needs no session."""

    requiredLength: int
    requiredUniqueChars: int
    requireUppercase: bool
    requireLowercase: bool
    requireDigit: bool
    requireNonAlphanumeric: bool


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


class SecondFactorRequest(LoginRequest):
    """The body of ``POST /api/auth/login/second-factor``: a login with one of the account's recovery codes."""

    code: str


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


LoginResponse = Union[TokenResponse, PasswordChangeRequiredResponse, PasskeyRequiredResponse]
