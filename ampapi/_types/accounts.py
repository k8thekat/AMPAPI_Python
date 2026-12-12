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

__all__: tuple[str, ...] = (
    "AccessTokenRequest",
    "AccessTokenResponse",
    "AccountTokenResponse",
    "CreatedAccessTokenResponse",
    "CreatedAccountTokenResponse",
    "DeletedUserResponse",
    "InviteAcceptRequest",
    "InviteAcceptedResponse",
    "InvitePreviewResponse",
    "InviteRequest",
    "InviteResponse",
    "InviteTokenResponse",
    "PasswordChangeRequest",
    "PermissionNode",
    "PermissionsResponse",
    "PreferencesData",
    "ProfileRequest",
    "ProfileResponse",
    "ProfileSessionResponse",
    "RevokedSessionsResponse",
    "RoleRequest",
    "RoleResponse",
    "RoleUpdateRequest",
    "SSHKeyRequest",
    "SSHKeyResponse",
    "ServiceAccountCreateRequest",
    "ServiceAccountTokenExpiryResponse",
    "UserCreateRequest",
    "UserResponse",
    "UserUpdateRequest",
)


class AccessTokenRequest(TypedDict):
    """The body of ``POST /api/profile/tokens`` and ``POST /api/users/{id}/tokens``."""

    name: str
    expiresInDays: int


class AccessTokenResponse(TypedDict):
    """One of the logged in user's access tokens, from ``GET /api/profile/tokens``. The token's secret isn't part of it."""

    id: str
    name: str
    "The name the token was made with."
    createdAt: str
    expiresAt: str
    "When AMP stops taking the token."
    lastUsedAt: Optional[str]
    """When the token last sent a call, up to a minute behind.
    - `None` when the token was never used."""
    expired: bool
    """If the token is past `expiresAt` or not.
    - AMP lists an expired token until :meth:`AccountModule.revoke_access_token` removes it."""


class AccountTokenResponse(AccessTokenResponse):
    """One access token of a user, from ``GET /api/users/{id}/tokens``. The token's secret isn't part of it.

    A service account's token is made by another user, who is the token's `mintedBy`.
    """

    mintedBy: str
    """The ID of the user who made the token.
    - For a personal access token, the ID of the account the token acts as."""
    mintedByName: str
    "The username of the user who made the token, as it was when the token was made."
    revokedAt: Optional[str]
    """When AMP revoked the token in place, because the token's maker lost a permission or was deleted.
    - `None` for a token AMP hasn't revoked.
    - AMP refuses a revoked token, and lists the token until :meth:`AccountModule.revoke_user_token` removes it."""
    revokedReason: Optional[str]
    """Why AMP revoked the token in place, ``"minterLostPermissions"`` or ``"minterDeleted"``.
    - `None` for a token AMP hasn't revoked."""


class CreatedAccessTokenResponse(TypedDict):
    """``POST /api/profile/tokens`` (201), a new personal access token with its secret."""

    token: AccessTokenResponse
    secret: str
    """The token's secret, for :class:`TokenSession`.
    - AMP shows the secret in this reply only, and keeps a hash of it."""


class CreatedAccountTokenResponse(TypedDict):
    """``POST /api/users/{id}/tokens`` (201), a new service account token with its secret."""

    token: AccountTokenResponse
    secret: str
    """The token's secret, for :class:`TokenSession`.
    - AMP shows the secret in this reply only, and keeps a hash of it."""


class DeletedUserResponse(TypedDict):
    """``DELETE /api/users/{id}``, which answers 200 with a body where other deletes answer 204."""

    # TODO: Check against a live capture; typed from AMP's OpenAPI `UserDeletedDto` and `ApiError` alone (#3-56.3ab).
    # Every delete so far had no warnings; a warning needs a cleanup step to fail.
    warnings: list[CodedErrorResponse]
    "The parts of the user's data AMP couldn't remove. The user is deleted either way."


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


class PasswordChangeRequest(TypedDict):
    """The body of ``POST /api/profile/password``."""

    currentPassword: str
    newPassword: str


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


class SSHKeyRequest(TypedDict):
    """The body of ``POST /api/profile/sshkeys`` and ``POST /api/users/{id}/sshkeys``."""

    key: str
    label: Optional[str]
    expiresAt: Optional[str]


class SSHKeyResponse(TypedDict):
    """One of the logged in user's SFTP keys, from ``GET /api/profile/sshkeys``.

    Adding a key answers with an :class:`SSHKeyResponse` too. A service account's SFTP keys from
    ``GET /api/users/{id}/sshkeys`` have the same fields.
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


class ServiceAccountCreateRequest(TypedDict):
    """The body of ``POST /api/users/service-accounts``."""

    userName: str
    displayName: Optional[str]
    roleIds: Optional[list[str]]


class ServiceAccountTokenExpiryResponse(TypedDict):
    """One service account from ``GET /api/users/token-expiry``, with a token that still works."""

    userId: str
    "The service account's ID."
    expiresAt: str
    "When the service account's first working token to expire runs out."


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
    kind: str
    """As AMP sends it, an :class:`AccountKind` value, ``"Person"`` or ``"Service"``. `AccountKind(kind)` gives the enum
    member."""
    createdBy: Optional[str]
    """The ID of the user who made the service account.
    - `None` for a person's account."""


class UserUpdateRequest(TypedDict):
    """The body of ``PUT /api/users/{id}``. A key left out keeps the user's value."""

    displayName: NotRequired[str]
    email: NotRequired[str]
    roleIds: NotRequired[list[str]]
    suspended: NotRequired[bool]
    passwordExpires: NotRequired[bool]
    requirePasswordChange: NotRequired[bool]
