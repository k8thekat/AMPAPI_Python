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
    "SettingAction",
    "SettingSpec",
    "SettingValues",
    "SettingsManifestResponse",
)


class SettingAction(TypedDict):
    """A button from :attr:`SettingsManifestResponse.actions`, run by ``POST /api/settings/actions/{id}``."""

    id: str
    """eg. ``"smtp.test"`` or ``"templates.sync"``."""
    category: str
    "The :attr:`SettingSpec.category` it sits under."
    subcategory: str
    """The :attr:`SettingSpec.subcategory` the button sits at the end of, eg. ``"steam"`` or ``"api-browser"``.
    - Empty when the button follows the whole `category`."""


class SettingsManifestResponse(TypedDict):
    """``GET /api/settings/manifest``, every platform setting with its current value."""

    specs: list[SettingSpec]
    values: SettingValues
    """A setting's `fieldName` to its value. Every value is a string, eg. ``"587"``, ``"true"`` or ``"[]"``."""
    secretHasValue: dict[str, bool]
    "A secret setting's `fieldName` to if it holds a value."
    actions: list[SettingAction]
    unavailable: dict[str, str]
    """A setting that can't be changed, to a translation key saying why, eg. ``"preview.crashReportsLocked"``."""


class SettingSpec(TypedDict):
    """One setting from :attr:`SettingsManifestResponse.specs`.

    Shard settings and templates use the same shape.
    """

    fieldName: str
    """The setting's key in :attr:`SettingsManifestResponse.values`, eg. ``"smtp.host"``.

    A shard field starting with ``$`` is a field AMP keeps for every template, eg. ``"$MaxUsers"``.
    """
    paramFieldName: str
    effectiveKey: str
    "`paramFieldName` when it's set, else `fieldName`."
    required: bool
    hidden: bool
    platform: int
    deployment: int
    conditionSetting: str
    """Another setting's `fieldName` this one depends on, eg. ``"ServerType"``."""
    conditionValue: str
    """The value `conditionSetting` needs for this one to apply, eg. ``"Paper"``."""
    defaultValue: Optional[str]
    """`None` for no default.
    - Always `None` on the platform settings."""
    meta: str
    category: str
    """eg. ``"email"`` or ``"security"``."""
    subcategory: str
    special: str
    displayName: str
    """A translation key for the name, eg. ``"settings.smtp.host.name"``."""
    description: str
    "A translation key, like `displayName`."
    keywords: str
    inputType: str
    """eg. ``"text"``, ``"multiline"``, ``"number"``, ``"quantity"``, ``"checkbox"``, ``"select"``, ``"list"``,
    ``"password"``, ``"credential:Smtp"``, ``"ipbinding"`` (spires), or ``"enum"``, ``"combo"`` and ``"Password"`` (templates)."""
    isSecret: bool
    placeholder: str
    suffix: str
    order: int
    readOnly: bool
    isFlagArgument: bool
    flagValue: str
    includeInCommandLine: bool
    includeInConfigFile: bool
    skipIfEmpty: bool
    enumValues: dict[str, str]
    """A value to its label: a translation key for a ``"select"``, the unit itself for a ``"quantity"``. Often empty."""
    valueSourceId: str
    """Where the candidate values come from, eg. ``"mojang.versions"``. See :meth:`ShardModule.get_shard_setting_candidates`."""
    minValue: Optional[float]
    "`None` for no lower limit."
    maxValue: Optional[float]
    "`None` for no upper limit."
    isHostCap: bool
    multiplier: Optional[float]
    "AMP reads a template's value but doesn't use it yet, and every setting it sends has it `None`."
    multipleOf: Optional[float]
    "`None` for any step."
    maxLength: int
    listValuePrefix: str
    listValueSeparator: str
    excludeFromImport: bool


# A settings change: each setting's `fieldName`, from its settings manifest, to the new value as a string.
SettingValues = dict[str, str]
