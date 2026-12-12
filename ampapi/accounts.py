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

import logging
from enum import Enum
from typing import TYPE_CHECKING, Any, Optional, cast

from .base import Base, session_only
from .objects import Preferences

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ._types import (
        AccessTokenRequest,
        AccessTokenResponse,
        AccountTokenResponse,
        CreatedAccessTokenResponse,
        CreatedAccountTokenResponse,
        DeletedUserResponse,
        InviteRequest,
        InviteResponse,
        InviteTokenResponse,
        PasskeyFlowResponse,
        PasskeyRegisteredResponse,
        PasskeyRegisterRequest,
        PasskeyResponse,
        PasswordChangeRequest,
        PermissionsResponse,
        ProfileRequest,
        ProfileResponse,
        ProfileSessionResponse,
        RecoveryCodesResponse,
        RecoveryCodesStatusResponse,
        RevokedSessionsResponse,
        RoleRequest,
        RoleResponse,
        RoleUpdateRequest,
        ServiceAccountCreateRequest,
        ServiceAccountTokenExpiryResponse,
        SSHKeyRequest,
        SSHKeyResponse,
        UserCreateRequest,
        UserResponse,
        UserUpdateRequest,
    )
    from .session import Session

__all__ = ("AccountModule",)

LOGGER: logging.Logger = logging.getLogger(__name__)


class AccountModule(Base):
    """The calls for users, service accounts, roles, invites, access tokens and the logged in user's own profile.

    Taking an invite needs no account yet, so it's :meth:`Session.accept_invite`.

    .. versionadded:: 6.0.0

    """

    async def add_favourite(self, template_slug: str) -> Preferences:
        """Add a template to the logged in user's favourites.

        |coro|

        Endpoint: ``POST /api/users/me/preferences/favourites/{template_slug}``

        AMP puts the new favourite at the front of the list. Adding a favourite that's already there changes nothing.
        AMP doesn't check that the slug names a template.

        Parameters
        ----------
        template_slug : :class:`str`
            The template's slug, eg. ``"teeworlds"``.

        Returns
        -------
        :class:`Preferences`
            All of the logged in user's preferences.

        """
        result: dict[str, Any] = await self._request(method="POST", path=f"/api/users/me/preferences/favourites/{template_slug}")
        return Preferences.from_data(data=result)

    @session_only
    async def add_ssh_key(self, key: str, label: Optional[str] = None, *, expires_at: Optional[str] = None) -> SSHKeyResponse:
        """Add an SSH key to the logged in user's account, for SFTP.

        |coro|

        Endpoint: ``POST /api/profile/sshkeys``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        key : :class:`str`
            The public key line, eg. ``"ssh-ed25519 AAAA... laptop"``.
        label : Union[:class:`str`, None], optional
            A name for the key, by default None.
            - Without a label AMP names the key after the key line's comment, eg. ``"laptop"``.
            - A key line with no comment is named after its key type, eg. ``"ssh-ed25519"``.
        expires_at : Union[:class:`str`, None], optional
            When the key stops working, ISO 8601 like ``"2027-01-01T00:00:00Z"``, by default None.
            - Without an expiry the key never runs out.

        Returns
        -------
        :class:`SSHKeyResponse`
            The key AMP added.

        Raises
        ------
        AMPAPIRequestError
            **400** - If AMP doesn't support the key `sshKeys.error.unsupported`.\n
            **400** - If an RSA key is smaller than AMP's minimum size, from AMP's docs and not seen live.\n
            **409** - If the key is already on this account or another account `sshKeys.error.alreadyRegistered`.

        """
        data: SSHKeyRequest = {"key": key, "label": label, "expiresAt": expires_at}
        return await self._request(method="POST", path="/api/profile/sshkeys", data=data)

    @session_only
    async def add_user_ssh_key(
        self,
        user_id: str,
        key: str,
        label: Optional[str] = None,
        *,
        expires_at: Optional[str] = None,
    ) -> SSHKeyResponse:
        """Add an SSH key to a service account, for SFTP.

        |coro|

        Endpoint: ``POST /api/users/{user_id}/sshkeys``

        The service account reaches SFTP as its file permissions allow. A person adds an SSH key with :meth:`add_ssh_key`,
        logged in as that person.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The service account's ID.
        key : :class:`str`
            The public key line, eg. ``"ssh-ed25519 AAAA... deploy"``.
        label : Union[:class:`str`, None], optional
            A name for the key, by default None.
            - Without a label AMP names the key after the key line's comment, eg. ``"deploy"``.
            - A key line with no comment is named after its key type, eg. ``"ssh-ed25519"``.
        expires_at : Union[:class:`str`, None], optional
            When the key stops working, ISO 8601 like ``"2027-01-01T00:00:00Z"``, by default None.
            - Without an expiry the key never runs out.

        Returns
        -------
        :class:`SSHKeyResponse`
            The key AMP added.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the user is a person `sshKeys.error.personNotManaged`.\n
            **400** - If AMP can't read the key `sshKeys.error.badEncoding`.\n
            **400** - If `expires_at` is in the past `sshKeys.error.expiryPast`.\n
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the service account holds a permission the logged in user doesn't hold, from AMP's docs and not
            seen live. The error names each permission the logged in user lacks.\n
            **404** - If there's no user with that ID.\n
            **409** - If the key is already on this account or another account `sshKeys.error.alreadyRegistered`.

        """
        data: SSHKeyRequest = {"key": key, "label": label, "expiresAt": expires_at}
        return await self._request(method="POST", path=f"/api/users/{user_id}/sshkeys", data=data)

    @session_only
    async def begin_passkey_registration(self) -> PasskeyFlowResponse:
        """Start adding a passkey to the logged in user's account.

        |coro|

        Endpoint: ``POST /api/profile/passkeys/register/begin``

        The library holds no passkeys. Hand `options` to a WebAuthn authenticator, eg. a browser's
        ``navigator.credentials.create``, then send its answer to :meth:`complete_passkey_registration` with `flowId`.

        .. note::
            Passkeys only work through the panel's public HTTPS address, so the session's `url` has to be that address.
            :meth:`Session.get_capabilities` reads ``"Eligible"`` in `passkeyStatus` there.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        :class:`PasskeyFlowResponse`
            The flow's ID and the WebAuthn creation options.

        Raises
        ------
        AMPAPIRequestError
            **403** - If the session hasn't proved the password or a passkey recently, see :meth:`Session.reauth`. From
            AMP's docs and not seen live.\n
            **409** - If passkeys don't work at the panel's public address. The error's `code` says why. From AMP's
            docs and not seen live.\n
            **429** - If the caller's IP address has too many passkey flows open, from AMP's docs and not seen live.

        """
        return await self._request(method="POST", path="/api/profile/passkeys/register/begin", data={})

    @session_only
    async def complete_passkey_registration(
        self,
        flow_id: str,
        response: Mapping[str, Any],
        *,
        name: str = "",
    ) -> PasskeyRegisteredResponse:
        """Finish adding a passkey with the authenticator's answer to :meth:`begin_passkey_registration`.

        |coro|

        Endpoint: ``POST /api/profile/passkeys/register/complete``

        When the `Session` is enrolment-only (see :attr:`Session.enrolment_only`), AMP replaces its enrolment-only token
        with a full token, which the `Session` keeps.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        flow_id : :class:`str`
            The `flowId` from :meth:`begin_passkey_registration`.
        response : Mapping[:class:`str`, Any]
            The authenticator's answer, the WebAuthn `PublicKeyCredential` as JSON with base64url values:
            `id`, `rawId`, `type`, `extensions` and `response` (`attestationObject`, `clientDataJSON`, `transports`).
        name : :class:`str`, optional
            A name for the passkey, by default "".

        Returns
        -------
        :class:`PasskeyRegisteredResponse`
            The new passkey, and the full session's token when the `Session` held an enrolment-only session.

        Raises
        ------
        AMPAPIRequestError
            **400** - If AMP refuses the attestation, eg. a passkey the account already has
            `passkeys.error.registrationRejected`.\n
            **403** - If the session hasn't proved the password or a passkey recently, see :meth:`Session.reauth`. From
            AMP's docs and not seen live.

        """
        data: PasskeyRegisterRequest = {"flowId": flow_id, "response": response, "name": name}
        result: PasskeyRegisteredResponse = await self._request(method="POST", path="/api/profile/passkeys/register/complete", data=data)

        # AMP swaps an enrolment-only session for a full session here, so we keep the new token
        if result["session"] is not None:
            # Only a `Session` gets past `session_only`
            session: Session = cast("Session", self.session)
            session._store_token(data=result["session"])  # pyright: ignore[reportPrivateUsage]
        return result

    @session_only
    async def change_password(self, current_password: str, new_password: str) -> None:
        """Change the logged in user's password.

        |coro|

        Endpoint: ``POST /api/profile/password``

        AMP ends every other session of the logged in user and keeps the current session. The new password is kept for later
        logins.

        - AMP also ends the logged in user's SFTP connections to this spire.
        - A forced password change on the account is cleared.
        - The password's age starts again, for `passwordExpires`.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        current_password : :class:`str`
            The logged in user's current password.
        new_password : :class:`str`
            The new password; it has to pass :meth:`Session.get_password_policy`.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `current_password` is wrong `profile.error.wrongPassword`.\n
            **400** - If `new_password` is too weak `profile.error.weakPassword`. The error names only the first rule
            the password fails.

        """
        data: PasswordChangeRequest = {"currentPassword": current_password, "newPassword": new_password}
        await self._request(method="POST", path="/api/profile/password", data=data)
        # Only a `Session` gets past `session_only`
        session: Session = cast("Session", self.session)
        session._keep_password(password=new_password)  # pyright: ignore[reportPrivateUsage]

    @session_only
    async def create_access_token(self, name: str, expires_in_days: int) -> CreatedAccessTokenResponse:
        """Make a personal access token for the logged in user, for a :class:`TokenSession`.

        |coro|

        Endpoint: ``POST /api/profile/tokens``

        The token acts as the logged in user, with the logged in user's permissions at each call.
        :meth:`revoke_access_token` stops the token working before it expires.

        .. warning::
            AMP shows the token's `secret` in this reply only. Anyone holding the secret acts as the logged in user. Keep
            the secret as safe as a password.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        name : :class:`str`
            What the token is for, at most 64 characters once AMP trims it.
        expires_in_days : :class:`int`
            How many days the token works for, from 1 to 365.

        Returns
        -------
        :class:`CreatedAccessTokenResponse`
            The new token, and the `secret` to hand to :class:`TokenSession`.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `name` is empty `accessTokens.error.nameRequired`.\n
            **400** - If `name` is longer than 64 characters `accessTokens.error.nameTooLong`.\n
            **400** - If `expires_in_days` is outside 1 to 365 `accessTokens.error.expiryOutOfRange`.

        """
        data: AccessTokenRequest = {"name": name, "expiresInDays": expires_in_days}
        return await self._request(method="POST", path="/api/profile/tokens", data=data)

    @session_only
    async def create_invite(
        self,
        user_name: str,
        role_ids: list[str],
        expires_in_hours: int,
        *,
        display_name: Optional[str] = None,
    ) -> InviteTokenResponse:
        """Invite someone to make an account, see :meth:`Session.accept_invite`.

        |coro|

        Endpoint: ``POST /api/invites``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        user_name : :class:`str`
            The username the new account gets.
        role_ids : list[:class:`str`]
            The roles the new account gets.
            - AMP wants at least one role that exists.
        expires_in_hours : :class:`int`
            How long the invite code works for. AMP keeps the value between 1 and 720, so 0 becomes 1.
        display_name : Union[:class:`str`, None], optional
            The new account's display name, by default None.

        Returns
        -------
        :class:`InviteTokenResponse`
            The invite and its code.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `role_ids` is empty `access.error.inviteRoleRequired`.\n
            **400** - If no ID in `role_ids` matches a role `access.error.inviteRoleRequired`.\n
            **403** - If a role in `role_ids` carries a permission the logged in user doesn't hold, from AMP's docs and
            not seen live.\n
            **409** - If a user already has `user_name`.\n
            **409** - If an invite for `user_name` is still pending, from AMP's docs and not seen live.

        """
        data: InviteRequest = {"userName": user_name, "displayName": display_name, "roleIds": role_ids, "expiresInHours": expires_in_hours}
        return await self._request(method="POST", path="/api/invites", data=data)

    async def create_role(self, name: str, permissions: list[str], *, description: str = "") -> RoleResponse:
        """Make a role.

        |coro|

        Endpoint: ``POST /api/roles``

        Parameters
        ----------
        name : :class:`str`
            The role's name; no two roles can share a name.
        permissions : list[:class:`str`]
            The permission strings, eg. ``["users.read", "spire.*.shard.*.view"]``.
            - A leading ``-`` denies that permission.
            - AMP doesn't check that the permissions exist, so a typo grants nothing.
        description : :class:`str`, optional
            A description of the role, by default "".

        Returns
        -------
        :class:`RoleResponse`
            The new role.

        Raises
        ------
        AMPAPIRequestError
            **400** - If a role already has `name` `access.error.roleNameTaken`.\n
            **403** - If `permissions` grants access the logged in user doesn't have, from AMP's docs and not seen live.

        """
        data: RoleRequest = {"name": name, "description": description, "permissions": permissions}
        return await self._request(method="POST", path="/api/roles", data=data)

    async def create_service_account(
        self,
        user_name: str,
        *,
        display_name: Optional[str] = None,
        role_ids: Optional[list[str]] = None,
    ) -> UserResponse:
        """Make a service account, a user for a program, which never logs in.

        |coro|

        Endpoint: ``POST /api/users/service-accounts``

        A service account has no password and no email address. A program acts as the service account through an
        access token from :meth:`create_user_token`, sent with a :class:`TokenSession`.

        - The service account's `kind` is ``"Service"``, see :class:`AccountKind`.
        - The logged in user becomes the service account's `createdBy`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_name : :class:`str`
            The service account's username.
        display_name : Union[:class:`str`, None], optional
            The service account's display name, by default None.
        role_ids : Union[list[:class:`str`], None], optional
            The roles to give the service account, by default None for no roles.
            - AMP drops an ID that matches no role, without an error.
            - A service account can't hold a permission that starts with a wildcard, eg. ``">"`` or ``"*.audit.read"``.

        Returns
        -------
        :class:`UserResponse`
            The new service account.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `user_name` is empty `users.error.usernameRequired`.\n
            **400** - If a user already has `user_name` `users.error.usernameTaken`.\n
            **400** - If a role in `role_ids` grants a permission that starts with a wildcard, from AMP's docs and not
            seen live.\n
            **403** - If the logged in user lacks the users-create capability, from AMP's docs and not seen live.\n
            **403** - If the logged in user lacks the roles-assign capability and `role_ids` names a role, from AMP's docs
            and not seen live.\n
            **403** - If a role in `role_ids` carries a permission the logged in user doesn't hold, from AMP's docs and
            not seen live.

        """
        data: ServiceAccountCreateRequest = {"userName": user_name, "displayName": display_name, "roleIds": role_ids}
        return await self._request(method="POST", path="/api/users/service-accounts", data=data)

    @session_only
    async def create_user(
        self,
        user_name: str,
        password: str,
        *,
        email: Optional[str] = None,
        display_name: Optional[str] = None,
        role_ids: Optional[list[str]] = None,
        password_expires: bool = False,
        require_password_change: bool = False,
    ) -> UserResponse:
        """Make a user.

        |coro|

        Endpoint: ``POST /api/users``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        user_name : :class:`str`
            The new user's username.
        password : :class:`str`
            The new user's password.
            - The password has to pass :meth:`Session.get_password_policy`.
        email : Union[:class:`str`, None], optional
            The new user's email address, by default None for a user without an email address.
        display_name : Union[:class:`str`, None], optional
            The new user's display name, by default None.
        role_ids : Union[list[:class:`str`], None], optional
            The roles to give the new user, by default None.
            - A user can have no roles.
            - AMP drops an ID that matches no role, without an error.
        password_expires : :class:`bool`, optional
            If the password runs out after the platform's maximum age or not, by default False.
        require_password_change : :class:`bool`, optional
            If the new user has to change the password at their first login or not, by default False.

        Returns
        -------
        :class:`UserResponse`
            The new user.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the username is taken.\n
            **400** - If the password is shorter than the password policy allows `users.error.passwordTooShort`. The
            error's `params` holds the shortest length allowed as `min`, a string.

        """
        data: UserCreateRequest = {
            "userName": user_name,
            "password": password,
            "displayName": display_name,
            "email": email,
            "roleIds": role_ids if role_ids is not None else [],
            "passwordExpires": password_expires,
            "requirePasswordChange": require_password_change,
        }

        return await self._request(method="POST", path="/api/users", data=data)

    @session_only
    async def create_user_token(self, user_id: str, name: str, expires_in_days: int) -> CreatedAccountTokenResponse:
        """Make an access token for a service account, for a :class:`TokenSession`.

        |coro|

        Endpoint: ``POST /api/users/{user_id}/tokens``

        The token acts as the service account, with the service account's permissions at each call. A person makes a
        personal access token with :meth:`create_access_token`, logged in as that person.

        - The logged in user becomes the token's `mintedBy`.
        - If the logged in user later loses one of the service account's permissions, AMP revokes the token.
        - If the logged in user is deleted, AMP revokes the token too.
        - :meth:`revoke_user_token` stops the token working before it expires.

        .. warning::
            AMP shows the token's `secret` in this reply only. Anyone holding the secret acts as the service account.
            Keep the secret as safe as a password.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The service account's ID.
        name : :class:`str`
            What the token is for, at most 64 characters once AMP trims it.
        expires_in_days : :class:`int`
            How many days the token works for, from 1 to 365.

        Returns
        -------
        :class:`CreatedAccountTokenResponse`
            The new token, and the `secret` to hand to :class:`TokenSession`.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the user is a person `accessTokens.error.personNotMintable`.\n
            **400** - If `name` is empty `accessTokens.error.nameRequired`.\n
            **400** - If `name` is longer than 64 characters, from AMP's docs and not seen live.\n
            **400** - If `expires_in_days` is outside 1 to 365 `accessTokens.error.expiryOutOfRange`.\n
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the service account holds a permission the logged in user doesn't hold, from AMP's docs and not
            seen live. The error names each permission the logged in user lacks.\n
            **404** - If there's no user with that ID.

        """
        data: AccessTokenRequest = {"name": name, "expiresInDays": expires_in_days}
        return await self._request(method="POST", path=f"/api/users/{user_id}/tokens", data=data)

    async def delete_favourite(self, template_slug: str) -> Preferences:
        """Take a template out of the logged in user's favourites.

        |coro|

        Endpoint: ``DELETE /api/users/me/preferences/favourites/{template_slug}``

        Taking out a favourite that isn't there changes nothing.

        Parameters
        ----------
        template_slug : :class:`str`
            The template's slug, eg. ``"teeworlds"``.

        Returns
        -------
        :class:`Preferences`
            All of the logged in user's preferences.

        """
        result: dict[str, Any] = await self._request(method="DELETE", path=f"/api/users/me/preferences/favourites/{template_slug}")
        return Preferences.from_data(data=result)

    @session_only
    async def delete_invite(self, invite_id: str) -> None:
        """Revoke an invite, so its code stops working.

        |coro|

        Endpoint: ``DELETE /api/invites/{invite_id}``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        invite_id : :class:`str`
            The invite's ID.

        """
        await self._request(method="DELETE", path=f"/api/invites/{invite_id}")

    @session_only
    async def delete_other_profile_sessions(self) -> RevokedSessionsResponse:
        """End every session of the logged in user except this session.

        |coro|

        Endpoint: ``DELETE /api/profile/sessions/others``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        :class:`RevokedSessionsResponse`
            How many sessions AMP ended.

        """
        return await self._request(method="DELETE", path="/api/profile/sessions/others")

    @session_only
    async def delete_passkey(self, passkey_id: str) -> None:
        """Remove one of the logged in user's passkeys.

        |coro|

        Endpoint: ``DELETE /api/profile/passkeys/{passkey_id}``

        AMP wants a recent proof of the password to remove a passkey. If AMP answers
        ``"auth.error.recentProofRequired"``, call :meth:`Session.reauth`, then try again.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        passkey_id : :class:`str`
            The passkey's `id` from :meth:`get_passkeys`.

        Raises
        ------
        AMPAPIRequestError
            **409** - If the logged in user has no other passkey and the passkey policy is ``"Required"``, from AMP's
            docs and not seen live.\n
            **409** - If the passkey is the only way into an account with no password, from AMP's docs and not seen live.

        """
        await self._request(method="DELETE", path=f"/api/profile/passkeys/{passkey_id}")

    @session_only
    async def delete_profile_session(self, session_id: str) -> None:
        """End one of the logged in user's sessions.

        |coro|

        Endpoint: ``DELETE /api/profile/sessions/{session_id}``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        session_id : :class:`str`
            The session's `id` from :meth:`get_profile_sessions`.

        """
        await self._request(method="DELETE", path=f"/api/profile/sessions/{session_id}")

    async def delete_role(self, role_id: str) -> None:
        """Delete a role.

        |coro|

        Endpoint: ``DELETE /api/roles/{role_id}``

        AMP takes the role off each member's `roleIds`, and each member loses the role's permissions. A role's
        `RoleResponse.memberCount` says how many users that is.

        Parameters
        ----------
        role_id : :class:`str`
            The role's ID.

        Raises
        ------
        AMPAPIRequestError
            **400** - If AMP rejects the deletion while it saves the change, which AMP's docs call "the role store
            rejected the deletion", from AMP's docs and not seen live.\n
            **403** - If the role carries a permission the logged in user doesn't hold, from AMP's docs and not seen live.\n
            **404** - If there's no role with that ID.\n
            **409** - If the logged in user is a member of the role `access.error.cannotDeleteOwnRole`.

        """
        await self._request(method="DELETE", path=f"/api/roles/{role_id}")

    @session_only
    async def delete_ssh_key(self, ssh_key_id: str) -> None:
        """Remove one of the logged in user's SSH keys.

        |coro|

        Endpoint: ``DELETE /api/profile/sshkeys/{ssh_key_id}``

        AMP ends any SFTP session the key opened.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        ssh_key_id : :class:`str`
            The key's `id` from :meth:`get_ssh_keys`.

        """
        await self._request(method="DELETE", path=f"/api/profile/sshkeys/{ssh_key_id}")

    async def delete_user(self, user_id: str) -> DeletedUserResponse:
        """Delete a user; their sessions stop working.

        |coro|

        Endpoint: ``DELETE /api/users/{user_id}``

        AMP also deletes:

        - The user's passkeys.
        - The user's preferences.
        - Every schedule that runs as the user.

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.

        Returns
        -------
        :class:`DeletedUserResponse`
            The parts of the clean up that failed, if any. The user is deleted either way.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `user_id` is the logged in user's ID, from AMP's docs and not seen live.\n
            **404** - If there's no user with that ID.

        """
        return await self._request(method="DELETE", path=f"/api/users/{user_id}")

    @session_only
    async def delete_user_ssh_key(self, user_id: str, ssh_key_id: str) -> None:
        """Remove one of a service account's SSH keys.

        |coro|

        Endpoint: ``DELETE /api/users/{user_id}/sshkeys/{ssh_key_id}``

        AMP ends any SFTP session the key opened.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The service account's ID.
        ssh_key_id : :class:`str`
            The key's `id` from :meth:`get_user_ssh_keys`.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the user is a person `sshKeys.error.personNotManaged`.\n
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the service account holds a permission the logged in user doesn't hold, from AMP's docs and not
            seen live.\n
            **404** - If there's no user with that ID.\n
            **404** - If the service account has no key with that ID.

        """
        await self._request(method="DELETE", path=f"/api/users/{user_id}/sshkeys/{ssh_key_id}")

    @session_only
    async def generate_recovery_codes(self) -> RecoveryCodesResponse:
        """Make a new set of recovery codes for the logged in account, for :meth:`Session.second_factor`.

        |coro|

        Endpoint: ``POST /api/profile/recovery-codes``

        AMP wants a recent proof of the password to make new codes. A fresh login counts. Later on, if AMP answers
        ``"auth.error.recentProofRequired"``, call :meth:`Session.reauth`, then try again.

        .. warning::
            AMP never shows the codes again, so keep them somewhere safe. The new set replaces the old set.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        :class:`RecoveryCodesResponse`
            The new codes.

        """
        return await self._request(method="POST", path="/api/profile/recovery-codes", data={})

    @session_only
    async def get_access_tokens(self) -> list[AccessTokenResponse]:
        """Get the logged in user's personal access tokens.

        |coro|

        Endpoint: ``GET /api/profile/tokens``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Returns
        -------
        list[:class:`AccessTokenResponse`]
            The tokens, newest first, without their secrets. An expired token is listed until :meth:`revoke_access_token`
            removes it.

        """
        return await self._request(method="GET", path="/api/profile/tokens")

    @session_only
    async def get_invites(self) -> list[InviteResponse]:
        """Get the invites, pending and accepted.

        |coro|

        Endpoint: ``GET /api/invites``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        list[:class:`InviteResponse`]
            The invites; a revoked invite isn't listed.

        """
        return await self._request(method="GET", path="/api/invites")

    @session_only
    async def get_passkeys(self) -> list[PasskeyResponse]:
        """Get the logged in user's passkeys.

        |coro|

        Endpoint: ``GET /api/profile/passkeys``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        list[:class:`PasskeyResponse`]
            The passkeys.

        """
        return await self._request(method="GET", path="/api/profile/passkeys")

    async def get_permissions(self) -> PermissionsResponse:
        """Get the logged in user's grants, along with every permission AMP knows about.

        |coro|

        Endpoint: ``GET /api/me/permissions``

        Returns
        -------
        :class:`PermissionsResponse`
            The grants, the catalog and the logged in user's role IDs.

        """
        return await self._request(method="GET", path="/api/me/permissions")

    async def get_preferences(self) -> Preferences:
        """Get the logged in user's web panel preferences.

        |coro|

        Endpoint: ``GET /api/users/me/preferences``

        Returns
        -------
        :class:`Preferences`
            The preferences. A preference never set is `None`.

        """
        result: dict[str, Any] = await self._request(method="GET", path="/api/users/me/preferences")
        return Preferences.from_data(data=result)

    async def get_profile(self) -> ProfileResponse:
        """Get the logged in user's account.

        |coro|

        Endpoint: ``GET /api/profile``

        Returns
        -------
        :class:`ProfileResponse`
            The logged in user's ID, names and email.

        """
        return await self._request(method="GET", path="/api/profile")

    @session_only
    async def get_profile_sessions(self) -> list[ProfileSessionResponse]:
        """Get the logged in user's sessions, this session included.

        |coro|

        Endpoint: ``GET /api/profile/sessions``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        list[:class:`ProfileSessionResponse`]
            The sessions, with `isCurrent` set on this session.

        """
        return await self._request(method="GET", path="/api/profile/sessions")

    @session_only
    async def get_recovery_codes_status(self) -> RecoveryCodesStatusResponse:
        """Get how many of the logged in account's recovery codes are left.

        |coro|

        Endpoint: ``GET /api/profile/recovery-codes``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        :class:`RecoveryCodesStatusResponse`
            The codes left out of the set, when the set was made, and if the set is running low.

        """
        return await self._request(method="GET", path="/api/profile/recovery-codes")

    async def get_role(self, role_id: str) -> RoleResponse:
        """Get one role.

        |coro|

        Endpoint: ``GET /api/roles/{role_id}``

        Parameters
        ----------
        role_id : :class:`str`
            The role's ID.

        Returns
        -------
        :class:`RoleResponse`
            The role.

        Raises
        ------
        AMPAPIRequestError
            **404** - If there's no role with that ID.\n
            **404** - If the ID names the hidden role AMP keeps for each user, from AMP's docs and not seen live.

        """
        return await self._request(method="GET", path=f"/api/roles/{role_id}")

    async def get_roles(self) -> list[RoleResponse]:
        """Get the roles. A fresh panel has no roles.

        |coro|

        Endpoint: ``GET /api/roles``

        Returns
        -------
        list[:class:`RoleResponse`]
            The roles by name, ignoring case. The hidden role AMP keeps for each user isn't listed.

        """
        return await self._request(method="GET", path="/api/roles")

    @session_only
    async def get_ssh_keys(self) -> list[SSHKeyResponse]:
        """Get the logged in user's SSH keys.

        |coro|

        Endpoint: ``GET /api/profile/sshkeys``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Returns
        -------
        list[:class:`SSHKeyResponse`]
            The keys.

        """
        return await self._request(method="GET", path="/api/profile/sshkeys")

    @session_only
    async def get_token_expiry(self) -> list[ServiceAccountTokenExpiryResponse]:
        """Get when each service account's next access token expires.

        |coro|

        Endpoint: ``GET /api/users/token-expiry``

        The web panel's user list marks a service account whose tokens run out soon from this call.

        - A service account is listed only when the logged in user holds every permission the service account holds.
        - A service account is listed only while the service account has a token that still works.
        - A person's tokens are never listed.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Returns
        -------
        list[:class:`ServiceAccountTokenExpiryResponse`]
            One entry for each service account listed, with the date the service account's next working token
            expires.

        Raises
        ------
        AMPAPIRequestError
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.

        """
        return await self._request(method="GET", path="/api/users/token-expiry")

    async def get_user(self, user_id: str) -> UserResponse:
        """Get one user.

        |coro|

        Endpoint: ``GET /api/users/{user_id}``

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.

        Returns
        -------
        :class:`UserResponse`
            The user.

        """
        return await self._request(method="GET", path=f"/api/users/{user_id}")

    async def get_users(self) -> list[UserResponse]:
        """Get every user.

        |coro|

        Endpoint: ``GET /api/users``

        Returns
        -------
        list[:class:`UserResponse`]
            The users by username.

        """
        return await self._request(method="GET", path="/api/users")

    @session_only
    async def get_user_ssh_keys(self, user_id: str) -> list[SSHKeyResponse]:
        """Get a service account's SSH keys.

        |coro|

        Endpoint: ``GET /api/users/{user_id}/sshkeys``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The service account's ID.

        Returns
        -------
        list[:class:`SSHKeyResponse`]
            The keys, newest first.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the user is a person `sshKeys.error.personNotManaged`.\n
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the service account holds a permission the logged in user doesn't hold, from AMP's docs and not
            seen live.\n
            **404** - If there's no user with that ID.

        """
        return await self._request(method="GET", path=f"/api/users/{user_id}/sshkeys")

    @session_only
    async def get_user_tokens(self, user_id: str) -> list[AccountTokenResponse]:
        """Get a user's access tokens, for a service account or a person.

        |coro|

        Endpoint: ``GET /api/users/{user_id}/tokens``

        The logged in user has to hold every permission the user holds.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.

        Returns
        -------
        list[:class:`AccountTokenResponse`]
            The tokens, newest first, without their secrets. An expired token, or a token AMP revoked in place, is listed
            until :meth:`revoke_user_token` removes it.

        Raises
        ------
        AMPAPIRequestError
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the user holds a permission the logged in user doesn't hold, from AMP's docs and not seen live.\n
            **404** - If there's no user with that ID.

        """
        return await self._request(method="GET", path=f"/api/users/{user_id}/tokens")

    @session_only
    async def logout_user(self, user_id: str) -> None:
        """End every session of a user.

        |coro|

        Endpoint: ``POST /api/users/{user_id}/logout``

        Ending the logged in user's sessions ends this session too, so the next call logs in again.
        The user can log straight back in.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.

        """
        await self._request(method="POST", path=f"/api/users/{user_id}/logout", data={})

    @session_only
    async def rearm_invite(self, invite_id: str, expires_in_hours: Optional[int] = None) -> InviteTokenResponse:
        """Give an invite a new code, which stops the old code from working.

        |coro|

        Endpoint: ``POST /api/invites/{invite_id}/rearm``

        The logged in user becomes the invite's creator.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        invite_id : :class:`str`
            The invite's ID.
        expires_in_hours : Union[:class:`int`, None], optional
            How long the new code works for, by default None for AMP's 72 hours.
            - AMP keeps the value between 1 and 720.

        Returns
        -------
        :class:`InviteTokenResponse`
            The invite and its new code.

        Raises
        ------
        AMPAPIRequestError
            **400** - If none of the invite's roles exist any more, from AMP's docs and not seen live.\n
            **404** - If there's no invite with that ID.\n
            **409** - If the invite was already accepted.

        """
        # With no body AMP uses its own default lifetime
        data: Optional[dict[str, int]] = None if expires_in_hours is None else {"expiresInHours": expires_in_hours}
        return await self._request(method="POST", path=f"/api/invites/{invite_id}/rearm", data=data)

    @session_only
    async def reset_user_password(self, user_id: str, new_password: str) -> None:
        """Set a user's password, which ends every session they have.

        |coro|

        Endpoint: ``POST /api/users/{user_id}/reset-password``

        Resetting the logged in user's password keeps the new password for later logins.

        - AMP also ends the user's SFTP connections.
        - If the user must change their password at the next login, that requirement stays, so the new password can be
          temporary.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.
        new_password : :class:`str`
            The new password; it has to pass :meth:`Session.get_password_policy`.

        """
        await self._request(method="POST", path=f"/api/users/{user_id}/reset-password", data={"newPassword": new_password})

        # Only a `Session` gets past `session_only`
        session: Session = cast("Session", self.session)
        if user_id == session.user_id:
            session._keep_password(password=new_password)  # pyright: ignore[reportPrivateUsage]

    @session_only
    async def revoke_access_token(self, token_id: str) -> None:
        """Revoke one of the logged in user's personal access tokens.

        |coro|

        Endpoint: ``DELETE /api/profile/tokens/{token_id}``

        AMP refuses the token from the next call on, and takes the token off :meth:`get_access_tokens`. An expired token
        is removed the same way.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        token_id : :class:`str`
            The token's `id` from :meth:`get_access_tokens`.

        Raises
        ------
        AMPAPIRequestError
            **404** - If the logged in user has no token with that ID.

        """
        await self._request(method="DELETE", path=f"/api/profile/tokens/{token_id}")

    @session_only
    async def revoke_user_token(self, user_id: str, token_id: str) -> None:
        """Revoke one of a user's access tokens.

        |coro|

        Endpoint: ``DELETE /api/users/{user_id}/tokens/{token_id}``

        AMP refuses the token from the next call on, and takes the token off :meth:`get_user_tokens`. An expired token,
        or a token AMP revoked by itself, eg. after the token's maker was deleted, is removed the same way.

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        .. versionadded:: 6.0.0

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.
        token_id : :class:`str`
            The token's `id` from :meth:`get_user_tokens`.

        Raises
        ------
        AMPAPIRequestError
            **403** - If the logged in user lacks the users-edit capability, from AMP's docs and not seen live.\n
            **403** - If the user holds a permission the logged in user doesn't hold, from AMP's docs and not seen live.\n
            **404** - If there's no user with that ID.\n
            **404** - If the user has no token with that ID.\n
            **503** - If AMP couldn't write the revoke to its audit log, from AMP's docs and not seen live. The token
            keeps working.

        """
        await self._request(method="DELETE", path=f"/api/users/{user_id}/tokens/{token_id}")

    @session_only
    async def set_passkey_name(self, passkey_id: str, name: str) -> None:
        """Rename one of the logged in user's passkeys.

        |coro|

        Endpoint: ``PATCH /api/profile/passkeys/{passkey_id}``

        .. note::
            AMP refuses this call from a :class:`TokenSession`.

        Parameters
        ----------
        passkey_id : :class:`str`
            The passkey's `id` from :meth:`get_passkeys`.
        name : :class:`str`
            The new name. AMP trims the name and keeps its first 64 characters, and takes an empty name as ``""``.

        Raises
        ------
        AMPAPIRequestError
            **404** - If the passkey isn't one of the logged in user's passkeys.

        """
        await self._request(method="PATCH", path=f"/api/profile/passkeys/{passkey_id}", data={"name": name})

    async def update_preferences(self, preferences: Preferences) -> Preferences:
        """Save the changes recorded on `preferences` for the logged in user, leaving the rest as AMP holds them.

        |coro|

        Endpoint: ``PATCH /api/users/me/preferences``

        .. code-block:: python

            # Read the preferences, change a preference and send the preferences back
            preferences: Preferences = await panel.get_preferences()
            preferences.streamer_mode = True
            await panel.update_preferences(preferences=preferences)

            # Or set only the preferences to change, with no read first
            await panel.update_preferences(preferences=Preferences(streamer_mode=True))

        - :class:`AMPSettings` says how `preferences` records the changes and when it clears them.
        - A list replaces the stored list, eg. `Preferences.favourite_app_slugs`.
        - :meth:`add_favourite` and :meth:`delete_favourite` change one favourite at a time.
        - :class:`Preferences` describes each preference.

        .. note::
            AMP reads `None` as "leave unchanged", so a preference changed to `None` is left out, and no preference
            can go back to `None` through this call. :meth:`Preferences.default` sets each one to the web panel's
            default instead.

        Parameters
        ----------
        preferences : :class:`Preferences`
            The preferences to change, eg. :meth:`get_preferences`'s reply with a preference changed, or a
            :class:`Preferences` made from keyword arguments.

        Returns
        -------
        :class:`Preferences`
            All of the logged in user's preferences.

        Raises
        ------
        ValueError
            If nothing was changed on `preferences`. Nothing is sent.\n
            If every change is to `None`. Nothing is sent.

        """
        # We send only the preferences changed on the object, as the rest may have been changed elsewhere since the read
        values: dict[str, Any] = {name: getattr(preferences, name) for name in preferences._edits}  # pyright: ignore[reportPrivateUsage]
        # A `None` is left out, so AMP keeps that preference
        body: dict[str, Any] = {
            self._key_name(name=name): value.value if isinstance(value, Enum) else value
            for name, value in self._without_none(mapping=values).items()
        }
        if not body:
            msg = "At least one preference must be changed on <Preferences> to a value other than None."
            raise ValueError(msg)
        result: dict[str, Any] = await self._request(method="PATCH", path="/api/users/me/preferences", data=body)
        # AMP saved them, so the object only records what's changed after this
        preferences.clear()
        return Preferences.from_data(data=result)

    async def update_profile(self, display_name: Optional[str] = None, *, email: Optional[str] = None) -> ProfileResponse:
        """Change the logged in user's display name and email. Anything left as `None` stays as it is.

        |coro|

        Endpoints: ``GET /api/profile`` when `display_name` is `None`, then ``PUT /api/profile``

        AMP clears the display name whenever the body leaves it out, so with `display_name` as `None` we read the
        current display name first and send it back. Pass ``""`` to clear the display name.

        Parameters
        ----------
        display_name : Union[:class:`str`, None], optional
            The new display name, ``""`` to clear it, by default None.
        email : Union[:class:`str`, None], optional
            The new email address, by default None. AMP doesn't check that the value is an email address.

        Returns
        -------
        :class:`ProfileResponse`
            The logged in user's account.

        Raises
        ------
        AMPAPIRequestError
            **400** - If another account already has `email`, from AMP's docs and not seen live.

        """
        if display_name is None:
            display_name = (await self.get_profile())["displayName"]
        data: ProfileRequest = {"displayName": display_name}

        if email is not None:
            data["email"] = email

        return await self._request(method="PUT", path="/api/profile", data=data)

    async def update_role(
        self,
        role_id: str,
        name: Optional[str] = None,
        permissions: Optional[list[str]] = None,
        *,
        description: Optional[str] = None,
    ) -> RoleResponse:
        """Change a role's name, description and permissions. Anything left as `None` stays as it is.

        |coro|

        Endpoint: ``PUT /api/roles/{role_id}``

        Parameters
        ----------
        role_id : :class:`str`
            The role's ID.
        name : Union[:class:`str`, None], optional
            The role's new name, by default None.
        permissions : Union[list[:class:`str`], None], optional
            The permission strings, which replace the role's old permissions, by default None.
            - A leading ``-`` denies that permission.
            - An empty list removes every permission.
        description : Union[:class:`str`, None], optional
            The role's new description, ``""`` to clear it, by default None.

        Returns
        -------
        :class:`RoleResponse`
            The changed role.

        Raises
        ------
        AMPAPIRequestError
            **400** - If another role already has `name` `access.error.roleNameTaken`.\n
            **400** - If `permissions` adds a grant starting with a wildcard, eg. ``">"`` or ``"*.audit.read"``, to a
            role a service account belongs to, from AMP's docs and not seen live.\n
            **403** - If the change adds or removes a permission the logged in user doesn't hold, from AMP's docs and
            not seen live.\n
            **404** - If there's no role with that ID.\n
            **409** - If the change would take permissions away from the logged in user, from AMP's docs and not seen
            live.

        """
        # We only send what changes. AMP keeps a value that's left out.
        data: RoleUpdateRequest = {}
        if name is not None:
            data["name"] = name
        if description is not None:
            data["description"] = description
        if permissions is not None:
            data["permissions"] = permissions

        return await self._request(method="PUT", path=f"/api/roles/{role_id}", data=data)

    async def update_user(
        self,
        user_id: str,
        *,
        display_name: Optional[str] = None,
        email: Optional[str] = None,
        role_ids: Optional[list[str]] = None,
        suspended: Optional[bool] = None,
        password_expires: Optional[bool] = None,
        require_password_change: Optional[bool] = None,
    ) -> UserResponse:
        """Change a user. Anything left as `None` stays as it is.

        |coro|

        Endpoint: ``PUT /api/users/{user_id}``

        Parameters
        ----------
        user_id : :class:`str`
            The user's ID.
        display_name : Union[:class:`str`, None], optional
            The new display name, ``""`` to clear it, by default None.
        email : Union[:class:`str`, None], optional
            The new email address, by default None. AMP doesn't check that the value is an email address.
        role_ids : Union[list[:class:`str`], None], optional
            The roles to give the user, which replace their old roles, by default None.
            - An empty list removes every role.
        suspended : Union[:class:`bool`, None], optional
            If the user is suspended or not, by default None.
            - Suspending a user ends their sessions, and those sessions stay ended once the user is let back in.
        password_expires : Union[:class:`bool`, None], optional
            If the password runs out after the platform's maximum age or not, by default None.
        require_password_change : Union[:class:`bool`, None], optional
            If the user has to change their password at their next login or not, by default None.
            - Turning `require_password_change` on ends the user's sessions, SFTP included, the same way suspending
              does.

        Returns
        -------
        :class:`UserResponse`
            The changed user.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the change turns on a password setting, or gives an email, for a service account, from AMP's
            docs and not seen live.\n
            **400** - If `role_ids` gives a service account a role with a grant starting with a wildcard, eg. ``">"``,
            from AMP's docs and not seen live.\n
            **403** - If the call comes through a :class:`TokenSession` and changes `suspended`, `password_expires` or
            `require_password_change`, from AMP's docs and not seen live.\n
            **404** - If there's no user with that ID.\n
            **409** - If the change would take permissions away from the logged in user, from AMP's docs and not seen
            live.

        """
        # We only send what changes. AMP keeps a value that's left out.
        data: UserUpdateRequest = {}
        if display_name is not None:
            data["displayName"] = display_name
        if email is not None:
            data["email"] = email
        if role_ids is not None:
            data["roleIds"] = role_ids
        if suspended is not None:
            data["suspended"] = suspended
        if password_expires is not None:
            data["passwordExpires"] = password_expires
        if require_password_change is not None:
            data["requirePasswordChange"] = require_password_change

        return await self._request(method="PUT", path=f"/api/users/{user_id}", data=data)
