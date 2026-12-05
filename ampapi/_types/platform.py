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
from .common import CodedErrorResponse  # noqa: TC001

__all__: tuple[str, ...] = (
    "BrandingResponse",
    "DiagnosticsResponse",
    "HealthStatusResponse",
    "MonitoringThresholdsResponse",
    "PanelUpdateResponse",
    "PlatformWarningResponse",
    "PreviewStatus",
    "PreviewUpdate",
    "SettingActionResponse",
    "SettingsSaveResponse",
    "UpdateRolledBack",
    "UpdateSpireBehind",
    "UpdateStatusResponse",
    "UpdateSystemAgentHold",
)


class BrandingResponse(TypedDict):
    """``GET /api/branding``, the names and logo the login page shows."""

    productName: str
    "Empty for AMP's own."
    loginHeading: str
    """The login page's heading.
    - Empty when the login page shows the web panel's default heading.
    - The default heading is in the visitor's language."""
    loginWelcomeText: str
    logoUrl: str
    defaultTheme: str
    """eg. ``"proteus"``, lower case where the settings say ``"Proteus"``."""


class DiagnosticsResponse(TypedDict):
    """``GET /api/support/diagnostics``, the details a support request asks for."""

    ampVersion: str
    codename: str
    buildCommit: str
    configuration: str
    """eg. ``"Production"``."""
    operatingSystem: str
    architecture: str
    hardwarePlatform: str
    cpuModel: str
    cpuTopology: str
    """Sockets, cores and threads, eg. ``"2S/1C/1T"``."""
    hostname: str
    totalRamMb: int
    virtualization: str
    """eg. ``"QEMU_KVM"``."""
    natsStatus: str
    """The message bus, ``"Connected"`` or ``"Disconnected"``."""
    # TODO: Drop the field doc once AMP reports its uptime (U11).
    # As of AMP 3.0.1 it counts from about the first diagnostics request, on a panel up for days.
    uptimeSeconds: int
    """Not the panel's uptime: it counts up, but not from when the panel started."""
    auditOrphanWrites: int
    auditRelaunchCarriedWrites: int
    ipv6: str
    """``"Unknown"``, ``"Unavailable"``, ``"Working"`` or ``"BlackHoled"``, with the reason in `ipv6Detail`."""
    ipv6Detail: str
    containerRuntime: str
    """``"Podman"`` or ``"Docker"``, empty when neither answered."""
    containerRuntimeVersion: str
    containerRuntimeVerdict: str
    """``"Unknown"`` before the first check, then ``"NotFound"``, ``"Usable"`` or ``"Unusable"``."""
    # TODO: Check against a live capture; typed from AMP's OpenAPI `DiagnosticsDto` alone (#3-56.2h).
    # Every capture has it `None`, with the runtime usable.
    containerRuntimeReason: Optional[CodedErrorResponse]
    "The coded reason behind `containerRuntimeVerdict`, when AMP gives a reason."


class HealthStatusResponse(TypedDict):
    """``GET /api/health/status``, which needs no session.

    `phase` runs through the first-run setup (``"setup-database"``, ``"setup-admin"``, ``"preview-licence"``) to ``"ready"``.
    Right after AMP has set up its own message bus, `phase` reads ``"starting"`` for a few seconds before ``"setup-admin"``.
    A panel with no licence reads ``"preview-licence"`` again.
    A machine joining as a spire reads ``"starting"`` until its enrolment is approved.
    """

    phase: str
    message: Optional[str]
    """A translation key, eg. ``"auth.setup.joining.awaitingApproval"`` while a joining machine waits for
    :meth:`EnrollmentModule.approve_spire_enrollment`."""
    preview: Optional[PreviewStatus]
    "Set on a preview build."
    messageParams: Optional[dict[str, str]]
    """Values for the `message` translation, eg. the `fingerprint` the panel's admin compares before approving."""
    plainText: bool
    "If this request came over plain HTTP from a public address, which the login page warns about."


class MonitoringThresholdsResponse(TypedDict):
    """``GET /api/monitoring/thresholds``, when the web panel warns about load, from the monitoring settings."""

    cpuWarningPercent: int
    cpuHighPercent: int
    ramWarning: str
    """Free memory with its unit, eg. ``"20%"``."""
    ramHigh: str
    diskWarning: str
    """Free disk with its unit, eg. ``"16GB"``."""
    diskHigh: str
    diskWarningShare: int
    diskHighShare: int


class PanelUpdateResponse(TypedDict):
    """``POST /api/updates/apply``, the panel's update to a newer AMP."""

    taskId: str
    """The update's task, which can't be followed: :meth:`TaskModule.get_task` answers 404 for the task, before the panel
    restarts and after. Watch :meth:`PlatformModule.get_health_status` instead."""


class PlatformWarningResponse(TypedDict):
    """One of the panel's warnings, from ``GET /api/monitoring/platform-warnings``."""

    id: str
    """The warning's code and its params joined, eg. ``"platform.warning.ipv6BlackHoled|vm5"``.
    - :meth:`PlatformModule.acknowledge_platform_warning` takes this ID."""
    code: str
    """A dotted key, eg. ``"platform.warning.ipv6BlackHoled"``."""
    params: dict[str, str]
    """Values for `code`'s text, eg. ``{"machine": "vm5"}``."""
    message: str
    dismissable: bool
    """If the warning can be acknowledged or not.
    - A warning that needs action can't be acknowledged."""


class PreviewStatus(TypedDict):
    """The preview build's countdown in :class:`HealthStatusResponse`."""

    expiresAt: str
    daysRemaining: Optional[int]
    """The days left, counted from the time the licence service vouched for, so a wrong machine clock doesn't change
    the count.
    - `None` until the licence service first answers."""
    reason: Optional[str]
    """Why the build is blocked, one of ``"expired"``, ``"clockWrong"``, ``"unreachable"`` or ``"unstamped"``.
    - `None` while the build runs normally."""
    update: Optional[PreviewUpdate]
    "Often `None`."


class PreviewUpdate(TypedDict):
    """The preview build's update check in :class:`PreviewStatus`."""

    state: str
    """``"current"``, ``"available"``, ``"installing"`` (an expired build putting the newer one in place) or ``"failed"``."""
    version: Optional[str]
    "The newer version, when a newer version exists."
    stream: Optional[str]
    reason: Optional[str]
    """An ``"updates.error.*"`` key on ``"failed"``."""


class SettingActionResponse(TypedDict):
    """``POST /api/settings/actions/{id}``, what a settings page button did."""

    detail: str
    """An English sentence with the counts, eg. ``"Synced 2 source(s), 0 updated - N templates available."``."""


class SettingsSaveResponse(TypedDict):
    """``POST /api/settings/values`` when the save went through only in part (AMP's `SettingsSaveResult`).

    A full save answers 204 with nothing.
    """

    # TODO: Check against a live capture; typed from AMP's OpenAPI `SettingsSaveResult` alone (#3-51.7, #3-56.2ak).
    # AMP's docs say one comes back when exposure is turned off and the agent refuses to remove ports 80 and 443.
    # Tried on AMP 3.0.2: `networking.exposePanel` turned off answered 204 with no body. A notice needs AMP's own HTTPS
    # front, which Let's Encrypt can't give the test VMs.
    notices: list[CodedErrorResponse]
    "What followed from the change and couldn't be done, each still to put right. The change itself stands."


# TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateRolledBackDto` alone (#3-47.8, #3-56.2g).
# Every capture has `rolledBack` `None`: no update has failed on the test VMs.
class UpdateRolledBack(TypedDict):
    """An update this machine tried and AMP's supervisor (``amp3-host``) took back, from :attr:`UpdateStatusResponse.rolledBack`."""

    version: str
    "The version that was taken back."
    kind: str
    """Why: ``"crash-loop"``, ``"never-ready"``, ``"revert"``, ``"payload"``, or empty when the record doesn't say."""
    atUtc: str
    reason: str
    "The reason as the supervisor logged it."


class UpdateSpireBehind(TypedDict):
    """A spire on an older AMP than the rest, from :attr:`UpdateStatusResponse.spiresBehind`, see :meth:`SpireModule.apply_spire_update`."""

    spireId: str
    name: str
    version: Optional[str]
    "The AMP version it reports, `None` when it's unknown."
    online: bool
    "If it can be told to update now."
    rolledBackFrom: Optional[str]
    "A newer version it tried and took back, `None` when it reports none."
    rolledBackKind: Optional[str]
    "Why, an :attr:`UpdateRolledBack.kind`; `None` when it's unknown."


class UpdateStatusResponse(TypedDict):
    """``GET /api/updates/check``, the panel's AMP version against the latest one. ``PUT /api/updates/stream`` answers with it too."""

    currentVersion: str
    stream: str
    """eg. ``"Mainline"`` or ``"Preview"``."""
    availableStreams: list[str]
    """eg. ``["Mainline", "Preview"]``."""
    latestVersion: str
    "Empty on a stream with no build yet."
    updateAvailable: bool
    mandatory: bool
    "If the current version is below the stream's lowest, so the update is forced."
    codename: str
    """eg. ``"Neptune"``."""
    releaseNotesUrl: str
    supervised: bool
    "If AMP runs under its supervisor (``amp3-host``), which an update needs."
    canApply: bool
    "If the panel can update itself."
    canChangeStream: bool
    note: Optional[str]
    """A translation key, eg. ``"updates.error.streamMissing"`` on a stream with no build yet."""
    installationVersion: str
    "The highest version any spire reports."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateStatusDto` alone (#3-47.8, #3-56.2ao).
    # Every capture has it empty.
    spiresBehind: list[UpdateSpireBehind]
    "The spires on an older version than `installationVersion`, each updated separately."
    canUpdateSpires: bool
    packageManaged: bool
    "If the machine's package manager updates AMP, so nothing here can."
    # TODO: Check against a live capture; typed from AMP's OpenAPI `UpdateStatusDto` alone (#3-47.8, #3-56.2g).
    # Every capture has it `None`.
    rolledBack: Optional[UpdateRolledBack]
    "The update this machine last took back, `None` when there's none."
    systemAgentHold: Optional[UpdateSystemAgentHold]
    """The offered version, when AMP holds it back until the machine's system agent is updated.
    - `None` when no version is held back.
    - Its `installerUrl` is the version's installer, which updates the system agent."""


# TODO: Check against a live capture; typed from AMP 3.0.2's OpenAPI `SystemAgentHoldDto` alone (#3-65).
# Every capture has `systemAgentHold` `None`, as no update was held back on the test VMs.
class UpdateSystemAgentHold(TypedDict):
    """A version AMP holds back until the system agent is updated, from :attr:`UpdateStatusResponse.systemAgentHold`."""

    version: str
    "The version held back."
    requiredContract: int
    "The system agent's launch contract the version needs."
    reportedContract: int
    "The launch contract the machine's system agent reports, see :attr:`FirewallStatus.launchContract`."
    installerUrl: Optional[str]
    "Where to download the version's installer for the machine's system, `None` when the release lists no installer."
