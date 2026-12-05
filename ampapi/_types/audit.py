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

# The names below are read at run time by `typing.get_type_hints`, so they can't sit under `TYPE_CHECKING`.
from .common import Principal, WrappedID  # noqa: TC001

__all__: tuple[str, ...] = (
    "AuditActionCount",
    "AuditEvent",
    "AuditFacetsResponse",
    "AuditOriginCount",
    "AuditPageResponse",
    "AuditRoot",
    "AuditRootsPageResponse",
    "AuditTreeNode",
    "AuditTreeResponse",
    "AuditUserCount",
)


class AuditActionCount(TypedDict):
    """One action and how often it was logged, from :attr:`AuditFacetsResponse.actions`."""

    action: str
    count: int


class AuditEvent(TypedDict):
    """One audit log entry, from :attr:`AuditPageResponse.items`."""

    id: str
    tenantId: str
    timestamp: str
    severity: int
    """An :class:`AuditSeverity` number: 0 ``"Info"``, 1 ``"Warning"`` or 2 ``"Security"``, the names the `min_severity` filter
    takes."""
    principal: Principal
    "Who or what did it."
    action: str
    """eg. ``"ShardCreated"`` or ``"SharedCredentialDeleted"``."""
    targetType: str
    """eg. ``"Shard"``, ``"User"`` or ``"Setting"``."""
    targetId: str
    taskId: Optional[str]
    correlationId: Optional[WrappedID]
    """Shared by every event in one flow. :meth:`AuditModule.get_audit_tree` takes the event's `correlationId["value"]`.
    `None` only for an event written before AMP kept flows."""
    actionId: Optional[WrappedID]
    "`None` only for an event written before AMP kept actions."
    causationActionId: Optional[WrappedID]
    "The action that led to this event's action, `None` for the event that started the flow."
    origin: int
    """An :class:`AuditOrigin` number: 0 ``"System"``, 1 ``"User"``, 2 ``"UserFlow"``, 3 ``"Scheduled"`` or 4
    ``"Impersonation"``, the names the `origin` filter takes."""
    rootPrincipal: Optional[Principal]
    "Who started the flow. `None` only for an event written before AMP kept flows, where `principal` stands in."
    details: Optional[str]
    "More about the event, as JSON in a string."
    originIp: Optional[str]
    "The address of the request behind the event, `None` for an event AMP raised by itself."
    originSpireId: Optional[str]
    "The spire that raised the event, `None` only for an event written before AMP kept the spire."
    originNode: str
    "The spire's host name."


class AuditFacetsResponse(TypedDict):
    """``GET /api/audit/facets``, what the audit log's filters can choose from."""

    actions: list[AuditActionCount]
    users: list[AuditUserCount]
    targetTypes: list[str]
    origins: list[AuditOriginCount]


class AuditOriginCount(TypedDict):
    """One origin and how often it was logged, from :attr:`AuditFacetsResponse.origins`."""

    origin: int
    """An :class:`AuditOrigin` number, eg. 1 for ``"User"``."""
    count: int


class AuditPageResponse(TypedDict):
    """``GET /api/audit``, one page of the audit log, newest first unless asked."""

    total: int
    "How many events match, over every page."
    page: int
    pageSize: int
    "50 unless asked; AMP caps it at 200."
    caughtUp: bool
    "`False` while AMP is still loading the audit log into its index, so the page may be missing events."
    items: list[AuditEvent]


class AuditRoot(TypedDict):
    """One flow of events, from :attr:`AuditRootsPageResponse.items`."""

    correlationId: str
    "The ID :meth:`AuditModule.get_audit_tree` takes."
    root: AuditEvent
    "The event that started the flow."
    eventCount: int
    startedAt: str
    endedAt: str
    maxSeverity: int
    "The highest :class:`AuditSeverity` number of any event in the flow."
    rootMissing: bool
    """`True` when AMP's index no longer holds the flow's first events, so the earliest event it holds is `root`."""


class AuditRootsPageResponse(TypedDict):
    """``GET /api/audit/roots``, one page of the audit log grouped into flows."""

    total: int
    page: int
    pageSize: int
    caughtUp: bool
    "`False` while AMP is still loading the audit log into its index, so the page may be missing flows."
    items: list[AuditRoot]


class AuditTreeNode(TypedDict):
    """One event in a flow and the events it led to, from :attr:`AuditTreeResponse.root`."""

    event: AuditEvent
    children: list[AuditTreeNode]


class AuditTreeResponse(TypedDict):
    """``GET /api/audit/tree/{correlation_id}``, every event in one flow."""

    correlationId: str
    rootMissing: bool
    """`True` when AMP's index no longer holds the flow's first events, so the tree starts at the earliest event it
    holds."""
    eventCount: int
    startedAt: str
    endedAt: str
    root: AuditTreeNode


class AuditUserCount(TypedDict):
    """One user and how many events they caused, from :attr:`AuditFacetsResponse.users`."""

    userId: str
    name: str
    count: int
