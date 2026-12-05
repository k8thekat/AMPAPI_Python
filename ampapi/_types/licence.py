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
    "LicenceAgreementResponse",
    "LicenceQueryResponse",
    "LicenceResponse",
    "LicenceStatusResponse",
    "LicenceTermsAcceptance",
    "LicenceTermsRequest",
)


class LicenceAgreementResponse(TypedDict):
    """``GET /api/licence/terms/agreement``, the licence terms a key may need accepted."""

    version: int
    "The current `termsVersion`, eg. 2."
    language: str
    title: str
    """eg. ``"AMP 2 to AMP 3 Licence Migration"``."""
    markdown: str
    "The terms, as Markdown."
    hash: str
    "The `agreementHash` a :class:`LicenceTermsAcceptance` sends back."
    fallbackFrom: Optional[str]
    """The language asked for when AMP had to send English instead, eg. ``"fr"``."""
    attestation: str
    "The sentence the person accepting the terms agrees to, sent back in a :class:`LicenceTermsAcceptance`."


class LicenceQueryResponse(TypedDict):
    """``POST /api/licence/query``, what a key gives, without activating it."""

    productName: str
    gradeName: str
    expires: Optional[str]
    "`None` for a lifetime licence."
    usage: int
    """How many installations already use the key.
    - A key can cover several installations."""
    alreadyActive: bool
    """If the key's edition is active here already.
    - Activating the key again refreshes the edition."""
    eligible: bool
    termsRequired: bool
    "If activating the key needs a terms acceptance."
    termsVersion: int
    requiredTermsVersion: int
    issuedAt: str


class LicenceResponse(TypedDict):
    """One licence from :attr:`LicenceStatusResponse.licences`, or the one ``POST /api/licence`` activated (201)."""

    spireId: str
    "The spire the licence is active on."
    spireName: str
    gradeId: str
    productName: str
    gradeName: str
    """eg. ``"Beta Preview"``."""
    state: str
    """What the activation file says alone: ``"Valid"``, ``"Expired"`` or ``"Invalid"``."""
    standing: str
    """What counts, with the licence service's last answer: ``"Active"``, ``"Grace"``, ``"Lapsed"``, ``"Revoked"``,
    ``"Disabled"``, ``"Unrecognised"``, ``"OutOfTouch"``, ``"Invalid"`` or ``"TermsRequired"``. Only ``"Active"`` and
    ``"Grace"`` allow shards."""
    expires: Optional[str]
    "`None` for a lifetime licence."
    graceEnds: Optional[str]
    "The web panel shows it as a date."
    usage: int
    limitKnown: bool
    shardLimit: Optional[int]
    "`None` until the licence service has answered, eg. 50."
    keyShardsTotal: Optional[int]
    "`None` until the licence service has answered."
    issuedAt: Optional[str]
    "`None` until the licence service has answered."
    termsVersion: Optional[int]
    "`None` until the licence service has answered."
    requiredTermsVersion: Optional[int]
    "`None` until the licence service has answered."


class LicenceStatusResponse(TypedDict):
    """``GET /api/licence``, the panel's licences and how many shards they allow."""

    licences: list[LicenceResponse]
    "Empty until a key is activated."
    shardCount: int
    otherInstallationShards: int
    licensed: bool
    confirmed: bool
    shardLimit: Optional[int]
    "0 with no licence, and `None` just after activating one until the licence service answers."
    shardCeiling: Optional[int]
    "0 with no licence, and `None` just after activating one until the licence service answers. It can be above the limit."
    lastVerifiedAt: Optional[str]
    "`None` until the licence service has answered."
    usingMockClient: bool


class LicenceTermsAcceptance(TypedDict):
    """The terms acceptance :meth:`LicenceModule.activate_licence` and :meth:`LicenceModule.accept_licence_terms` send.

    Its keys come from the web panel's code. AMP's checks on :meth:`LicenceModule.accept_licence_terms` require `agreementHash`,
    `attestation` and `locale`, not `termsVersion` or `clickedAt`. Fill it from :class:`LicenceAgreementResponse`.
    """

    termsVersion: int
    "The agreement's `version`."
    agreementHash: str
    "The agreement's `hash`."
    attestation: str
    "The agreement's `attestation`."
    locale: str
    """The language the terms were read in, eg. ``"en"``."""
    clickedAt: str
    "When the terms were accepted, ISO 8601."


class LicenceTermsRequest(LicenceTermsAcceptance):
    """The body of ``POST /api/licence/{spire_id}/{grade_id}/terms``: the acceptance and the key."""

    key: str
