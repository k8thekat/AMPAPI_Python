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
from typing import TYPE_CHECKING, Any, Optional, Self

from .base import Base
from .hubs import Hub
from .objects import SpireStatus

if TYPE_CHECKING:
    from ._types import (
        BackupPlaceResponse,
        DatastoreRequest,
        DatastoreResponse,
        DeletedShardPurgeResponse,
        PortClaimsResponse,
        SettingsManifestResponse,
        SettingValues,
        SpireImportItem,
        SpireImportPreflightResponse,
        SpireImportRequest,
        SpireImportResponse,
        SpireImportScanRequest,
        SpireImportScanResponse,
        SpireIPOptionResponse,
        SpirePortResponse,
        SpireResponse,
        SpireStartupEntry,
        SpireStartupResponse,
        SpireStorageResponse,
        SpireUsageIntervalResponse,
        SpireUsageResponse,
        UpdateStatusResponse,
    )
    from .panel import Panel
    from .session import Session, TokenSession
    from .shards import Shard

__all__ = (
    "Spire",
    "SpireModule",
)

LOGGER: logging.Logger = logging.getLogger(__name__)


class Spire(Hub):
    """A spire, AMP 3's name for an ADS or Target, with the calls that act on it.

    :meth:`Panel.get_spires` and :meth:`Panel.get_spire` make these, of the panel's `spire_class`, and the panel keeps
    one for each spire. Each method calls the panel's one with this spire's ID, eg. :meth:`get_state` is
    :meth:`SpireModule.get_spire_state`. The shards on it come from :meth:`get_shards`, and :meth:`create_shard` makes
    one there; both call :meth:`Panel.get_shards` and :meth:`Panel.create_shard`.

    A spire that has enrolled serves the whole panel API too, so a :class:`Panel` can talk to any of them. The data's
    `isLocal` is relative to the machine that answered, so the same spire can read `True` from one machine and `False`
    from another.

    Two spire objects are equal, and hash the same, when they have the same ID, so they work in sets and as dict keys.
    They sort by `display_name`.

    A spire object carries live events, see :class:`Hub`:

    - its own ``"spire_state"`` and ``"spire_presence"`` events, and the tasks aimed at it.
    - the events of each shard on it. A shard made on the spire or moved onto it is heard from then on, and a shard
      moved off the spire is no longer heard.

    .. versionadded:: 6.0.0

    Parameters
    ----------
    module : :class:`Panel`
        The panel the calls go through.
    data : :class:`SpireResponse`
        The spire as AMP sent it.

    Attributes
    ----------
    id : :class:`str`
        The spire's ID.
    display_name : :class:`str`
        The spire's name.
    data : :class:`SpireResponse`
        The spire as AMP sent it, when this object was made.
        - The panel brings `data` up to date each time the panel hands this object out again.
    session : :class:`Session` | :class:`TokenSession`
        The panel's session.
    state : Union[:class:`SpireStatus`, None]
        The latest :class:`SpireStatus` from a ``"spire_state"`` event, `None` until the first ``"spire_state"`` event
        for the spire comes.
        - The panel updates `state` every 3 seconds while a ``"spire_state"`` listener, stream or `wait_for` is on the
          spire or the panel.
        - With no ``"spire_state"`` listener, stream or `wait_for` on the spire or the panel, `state` keeps the last
          :class:`SpireStatus` the panel received, which is no longer current.
        - While the spire is offline, `state` isn't current either. AMP sends no ``"spire_state"`` event for the spire
          until a :class:`SpirePresence` reports the spire online again.
        - :meth:`get_state` reads a current :class:`SpireStatus` from AMP, and leaves `state` as it is.

    """

    _level = "spire"
    data: SpireResponse
    display_name: str
    id: str
    session: Session | TokenSession
    state: Optional[SpireStatus]
    # _module: SpireModule
    _module: Panel

    def __init__(self, module: Panel, data: SpireResponse) -> None:  # noqa: D107
        super().__init__(session=module.session)
        self._module = module
        self.data = data
        self.id = data["id"]
        self.display_name = data["displayName"]
        self.state = None

    def __hash__(self) -> int:  # noqa: D105
        return hash(self.id)

    def __eq__(self, other: object) -> bool:  # noqa: D105
        # Another type answers `NotImplemented`, so Python asks the other side, and sorting a mixed list raises (#3-51.3h)
        if not isinstance(other, Spire):
            return NotImplemented
        return self.id == other.id

    def __lt__(self, other: object) -> bool:  # noqa: D105
        if not isinstance(other, Spire):
            return NotImplemented
        return self.display_name < other.display_name

    def __repr__(self) -> str:  # noqa: D105
        return f"<{type(self).__name__} id={self.id!r} display_name={self.display_name!r}>"

    def _update_data(self, data: SpireResponse) -> None:
        """Take in the spire as AMP sent it again, from the panel.

        A subclass overrides it, calling it through `super()`, to refresh anything it works out from `data`.
        """
        self.data = data
        self.display_name = data["displayName"]

    def _hub_panel(self) -> Panel:
        return self._module

    async def apply_update(self) -> UpdateStatusResponse:
        """Update this spire's AMP, see :meth:`SpireModule.apply_spire_update`.

        |coro|

        """
        return await self._module.apply_spire_update(spire_id=self.id)

    async def create_datastore(
        self,
        name: str,
        path: str,
        *,
        is_default: bool = False,
        enabled: bool = True,
        soft_limit_mb: int = 0,
        tags: Optional[list[str]] = None,
    ) -> list[DatastoreResponse]:
        """Add a datastore to this spire, see :meth:`SpireModule.create_spire_datastore`.

        |coro|

        """
        return await self._module.create_spire_datastore(
            spire_id=self.id,
            name=name,
            path=path,
            is_default=is_default,
            enabled=enabled,
            soft_limit_mb=soft_limit_mb,
            tags=tags,
        )

    async def create_shard(
        self,
        template_slug: str,
        display_name: str,
        *,
        description: str = "",
        start_now: bool = False,
        start_on_boot: bool = False,
        credential_id: Optional[str] = None,
    ) -> Shard:
        """Make a shard on this spire from a template, see :meth:`Panel.create_shard`.

        |coro|

        """
        return await self._module.create_shard(
            template_slug=template_slug,
            display_name=display_name,
            spire_id=self.id,
            description=description,
            start_now=start_now,
            start_on_boot=start_on_boot,
            credential_id=credential_id,
        )

    async def delete(self, *, force: bool = False) -> None:
        """Remove this spire from the panel, see :meth:`SpireModule.delete_spire`.

        |coro|

        """
        await self._module.delete_spire(spire_id=self.id, force=force)

    async def delete_datastore(self, datastore_id: str) -> list[DatastoreResponse]:
        """Remove a datastore from this spire, see :meth:`SpireModule.delete_spire_datastore`.

        |coro|

        """
        return await self._module.delete_spire_datastore(spire_id=self.id, datastore_id=datastore_id)

    async def get_backup_place(self) -> BackupPlaceResponse:
        """Get where this spire stores new backups, see :meth:`SpireModule.get_spire_backup_place`.

        |coro|

        """
        return await self._module.get_spire_backup_place(spire_id=self.id)

    async def get_datastores(self) -> list[DatastoreResponse]:
        """Get this spire's datastores, see :meth:`SpireModule.get_spire_datastores`.

        |coro|

        """
        return await self._module.get_spire_datastores(spire_id=self.id)

    async def get_ip_options(self, *, include_auto: bool = False) -> list[SpireIPOptionResponse]:
        """Get the addresses a shard on this spire can bind to, see :meth:`SpireModule.get_spire_ip_options`.

        |coro|

        """
        return await self._module.get_spire_ip_options(spire_id=self.id, include_auto=include_auto)

    async def get_port_claims(self, *, consecutive_ports: int = 1) -> PortClaimsResponse:
        """Get the ports held on this spire, see :meth:`SpireModule.get_spire_port_claims`.

        |coro|

        """
        return await self._module.get_spire_port_claims(spire_id=self.id, consecutive_ports=consecutive_ports)

    async def get_ports(self) -> list[SpirePortResponse]:
        """Get the ports this spire's shards use, see :meth:`SpireModule.get_spire_ports`.

        |coro|

        """
        return await self._module.get_spire_ports(spire_id=self.id)

    async def get_settings_manifest(self) -> SettingsManifestResponse:
        """Get this spire's settings with their current values, see :meth:`SpireModule.get_spire_settings_manifest`.

        |coro|

        """
        return await self._module.get_spire_settings_manifest(spire_id=self.id)

    async def get_shards(self, *, include_deleted: bool = False) -> list[Shard]:
        """Get the shards on this spire, from :meth:`Panel.get_shards`.

        |coro|

        Endpoint: ``GET /api/shards``

        AMP has no route for one spire's shards, so we list every shard the logged in user can see and keep this
        spire's.

        Parameters
        ----------
        include_deleted : :class:`bool`, optional
            If deleted shards that aren't purged yet are listed too or not, by default False.
            - A deleted shard answers only :meth:`Shard.restore` and :meth:`Shard.purge`.

        Returns
        -------
        list[:class:`Shard`]
            The shards on this spire, each with the calls that act on it.

        """
        shards: list[Shard] = await self._module.get_shards(include_deleted=include_deleted)
        return [shard for shard in shards if shard.data["spireId"] == self.id]

    async def get_startup(self) -> list[SpireStartupResponse]:
        """Get this spire's shard start order, see :meth:`SpireModule.get_spire_startup`.

        |coro|

        """
        return await self._module.get_spire_startup(spire_id=self.id)

    async def get_state(self) -> SpireStatus:
        """Get this spire's current :class:`SpireStatus`, see :meth:`SpireModule.get_spire_state`.

        |coro|

        """
        return await self._module.get_spire_state(spire_id=self.id)

    async def get_usage(self) -> Optional[SpireUsageResponse]:
        """Get this spire's disk use from its last scan, see :meth:`SpireModule.get_spire_usage`.

        |coro|

        """
        return await self._module.get_spire_usage(spire_id=self.id)

    async def get_usage_interval(self) -> SpireUsageIntervalResponse:
        """Get how often this spire measures its disk use, see :meth:`SpireModule.get_spire_usage_interval`.

        |coro|

        """
        return await self._module.get_spire_usage_interval(spire_id=self.id)

    async def import_servers(self, items: list[SpireImportItem], *, enter_other_volumes: bool = False) -> SpireImportResponse:
        """Import game servers found by :meth:`scan_imports`, see :meth:`SpireModule.import_spire_servers`.

        |coro|

        """
        return await self._module.import_spire_servers(spire_id=self.id, items=items, enter_other_volumes=enter_other_volumes)

    async def preflight_import(self, items: list[SpireImportItem], *, enter_other_volumes: bool = False) -> SpireImportPreflightResponse:
        """Check game servers can be imported, see :meth:`SpireModule.preflight_spire_import`.

        |coro|

        """
        return await self._module.preflight_spire_import(spire_id=self.id, items=items, enter_other_volumes=enter_other_volumes)

    async def purge_deleted_shards(self, datastore_id: str) -> DeletedShardPurgeResponse:
        """Remove for good all deleted shards in one of this spire's datastores, see :meth:`SpireModule.purge_spire_deleted_shards`.

        |coro|

        """
        return await self._module.purge_spire_deleted_shards(spire_id=self.id, datastore_id=datastore_id)

    async def purge_expired_shards(self) -> DeletedShardPurgeResponse:
        """Remove for good this spire's deleted shards that are past keeping, see :meth:`SpireModule.purge_spire_expired_shards`.

        |coro|

        """
        return await self._module.purge_spire_expired_shards(spire_id=self.id)

    async def purge_orphan_directories(self, datastore_id: str) -> SpireUsageResponse:
        """Delete every orphan folder in a datastore, see :meth:`SpireModule.purge_spire_orphan_directories`.

        |coro|

        """
        return await self._module.purge_spire_orphan_directories(spire_id=self.id, datastore_id=datastore_id)

    async def purge_orphan_directory(self, datastore_id: str, name: str) -> SpireUsageResponse:
        """Delete one orphan folder in a datastore, see :meth:`SpireModule.purge_spire_orphan_directory`.

        |coro|

        """
        return await self._module.purge_spire_orphan_directory(spire_id=self.id, datastore_id=datastore_id, name=name)

    async def refresh(self) -> Self:
        """Read this spire from AMP again, so `data` and `display_name` are current, see :meth:`Panel.get_spire`.

        |coro|

        Its own calls, eg. :meth:`set_settings`, don't send the spire back, so call this after them when you need `data`.

        Returns
        -------
        Self
            This spire.

        """
        current: Spire = await self._module.get_spire(spire_id=self.id)
        # A spire object made by hand isn't the object the panel keeps, so it copies the fresh data from the panel's object
        if current is not self:
            self._update_data(data=current.data)

        return self

    async def rescan_usage(self) -> Optional[SpireUsageResponse]:
        """Measure this spire's disk use now, see :meth:`SpireModule.rescan_spire_usage`.

        |coro|

        """
        return await self._module.rescan_spire_usage(spire_id=self.id)

    async def scan_imports(self, roots: Optional[list[str]] = None, *, automatic: bool = False) -> SpireImportScanResponse:
        """Look for game servers from other panels on this spire, see :meth:`SpireModule.scan_spire_imports`.

        |coro|

        """
        return await self._module.scan_spire_imports(spire_id=self.id, roots=roots, automatic=automatic)

    async def set_backup_place(self, datastore_id: Optional[str]) -> BackupPlaceResponse:
        """Set where this spire stores new backups, see :meth:`SpireModule.set_spire_backup_place`.

        |coro|

        """
        return await self._module.set_spire_backup_place(spire_id=self.id, datastore_id=datastore_id)

    async def set_settings(self, values: SettingValues) -> None:
        """Change some of this spire's settings, see :meth:`SpireModule.set_spire_settings`.

        |coro|

        """
        await self._module.set_spire_settings(spire_id=self.id, values=values)

    async def set_startup(self, entries: list[SpireStartupEntry]) -> list[SpireStartupResponse]:
        """Set this spire's shard start order, see :meth:`SpireModule.set_spire_startup`.

        |coro|

        """
        return await self._module.set_spire_startup(spire_id=self.id, entries=entries)

    async def set_usage_interval(self, minutes: int) -> SpireStorageResponse:
        """Set how often this spire measures its disk use, see :meth:`SpireModule.set_spire_usage_interval`.

        |coro|

        """
        return await self._module.set_spire_usage_interval(spire_id=self.id, minutes=minutes)

    async def update_datastore(
        self,
        datastore_id: str,
        *,
        name: Optional[str] = None,
        path: Optional[str] = None,
        is_default: Optional[bool] = None,
        enabled: Optional[bool] = None,
        soft_limit_mb: Optional[int] = None,
        tags: Optional[list[str]] = None,
    ) -> list[DatastoreResponse]:
        """Change one of this spire's datastores, see :meth:`SpireModule.update_spire_datastore`.

        |coro|

        """
        return await self._module.update_spire_datastore(
            spire_id=self.id,
            datastore_id=datastore_id,
            name=name,
            path=path,
            is_default=is_default,
            enabled=enabled,
            soft_limit_mb=soft_limit_mb,
            tags=tags,
        )


class SpireModule(Base):
    """The calls for one spire, AMP 3's name for an ADS or Target, each taking its ID: settings, datastores, the backup
    place, addresses and ports, start order, disk use and purges, imports from other panels, the AMP update, the
    :class:`SpireStatus` and deleting the spire.

    The calls over all of the panel's spires, eg. :meth:`Panel.get_spires` and :meth:`Panel.get_spire_roster`, are on
    the :class:`Panel`. Joining a new spire to the panel is :class:`EnrollmentModule`.

    .. versionadded:: 6.0.0

    """

    async def apply_spire_update(self, spire_id: str) -> UpdateStatusResponse:
        """Update a spire's AMP to the panel's version.

        |coro|

        Endpoint: ``POST /api/updates/spires/{spire_id}``

        Only AMP on that spire restarts. The spire's shards keep running, and each shard's agent takes the new version
        when the shard next restarts.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`UpdateStatusResponse`
            The update status after the spire accepted, as :meth:`PlatformModule.get_update_status` reads it.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the spire already runs the panel's version `updates.error.spireCurrent`. The error's `params`
            holds the spire's display name as `spire`.\n
            **400** - If the spire is unknown or offline.\n
            **400** - If the spire refused the update.

        """
        return await self._request(method="POST", path=f"/api/updates/spires/{spire_id}", data={})

    async def create_spire_datastore(
        self,
        spire_id: str,
        name: str,
        path: str,
        *,
        is_default: bool = False,
        enabled: bool = True,
        soft_limit_mb: int = 0,
        tags: Optional[list[str]] = None,
    ) -> list[DatastoreResponse]:
        """Add a datastore, a folder shards are kept in, to a spire.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/datastores``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        name : :class:`str`
            The datastore's name.
        path : :class:`str`
            The folder on the spire, eg. ``"/opt/cubecoders/amp3/data/my_store"``. AMP doesn't check that the folder
            exists.
        is_default : :class:`bool`, optional
            If new shards go in this datastore or not, by default False.
        enabled : :class:`bool`, optional
            If new shards can be put in this datastore or not, by default True.
        soft_limit_mb : :class:`int`, optional
            The use in MB at which AMP stops putting new shards in this datastore, by default 0 for no limit. The
            shards already in the datastore keep running and can still grow.
        tags : Union[list[:class:`str`], None], optional
            Labels of your own, eg. ``["scratch"]``, by default None for no labels. AMP adds the storage medium it
            detects, eg. ``"HDD"``, to the labels.

        Returns
        -------
        list[:class:`DatastoreResponse`]
            Every datastore on the spire.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `name` or `path` is empty `datastore.error.nameAndPathRequired`.\n
            **400** - If another datastore on the spire has the same path `datastore.error.duplicatePath`. The error's
            `params` holds that datastore's `name` and the `path`.\n
            **400** - If AMP refuses the path.

        """
        data: DatastoreRequest = {
            "name": name,
            "path": path,
            "isDefault": is_default,
            "enabled": enabled,
            "softLimitMb": soft_limit_mb,
            "tags": tags if tags is not None else [],
        }

        return await self._request(method="POST", path=f"/api/spires/{spire_id}/datastores", data=data)

    async def delete_spire(self, spire_id: str, *, force: bool = False) -> None:
        """Remove a spire from the panel.

        |coro|

        Endpoint: ``DELETE /api/spires/{spire_id}``

        The machine keeps running AMP, and its health reads ``"waiting"``. The machine rejoined the panel only after AMP
        was reinstalled on it (see :meth:`EnrollmentModule.create_spire_enrollment`), and came back as a new spire with
        a new ID.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        force : :class:`bool`, optional
            If AMP should remove the spire even when it still holds shards or not, by default False. Forcing is for a
            machine that is gone: the spire's shards are deleted rather than purged, as their files went with the
            machine.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the spire is the one answering the call, its `isLocal` `True`. That spire can't be removed.\n
            **404** - If there's no spire with that ID.\n
            **409** - If the spire still holds shards and `force` is `False` `spire.error.hasShards`. The error's
            `params` holds the shard `count` as a string.

        """
        await self._request(method="DELETE", path=f"/api/spires/{spire_id}", parameters={"force": force})

    # TODO: Reword the warning once AMP refuses a datastore that still holds an orphan folder (U23).
    # As of AMP 3.0.1 the delete is still accepted, and the folder drops out of the API's sight.
    # The spire's usage lists the deleted datastore and its orphan until a rescan.
    async def delete_spire_datastore(self, spire_id: str, datastore_id: str) -> list[DatastoreResponse]:
        """Remove a datastore from a spire.

        |coro|

        Endpoint: ``DELETE /api/spires/{spire_id}/datastores/{datastore_id}``

        .. warning::
            AMP accepts it while the datastore still holds an orphan folder. The folder stays on disk, and with
            the datastore gone the API can't reach the folder to purge it. Adding a datastore at the same path again
            lists the folder once more. Purge the orphans first, see :meth:`purge_spire_orphan_directory`.

        .. note::
            :meth:`get_spire_usage` still lists the deleted datastore and its orphans until the next scan, eg.
            :meth:`rescan_spire_usage`.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : :class:`str`
            The datastore's ID.

        Returns
        -------
        list[:class:`DatastoreResponse`]
            Every datastore left on the spire.

        Raises
        ------
        AMPAPIRequestError
            **409** - If shards live in the datastore, deleted shards included `datastore.error.inUse`. The error's
            `params` holds the shard `count` as a string.\n
            **409** - If the datastore holds backups `datastore.error.holdsBackups`. The error's `params` holds the
            backup `count` as a string.\n
            **409** - If the datastore is where the spire stores new backups `datastore.error.backupPlace`. See
            :meth:`set_spire_backup_place`.

        """
        return await self._request(method="DELETE", path=f"/api/spires/{spire_id}/datastores/{datastore_id}")

    async def get_spire_backup_place(self, spire_id: str) -> BackupPlaceResponse:
        """Get where a spire stores new backups, see :meth:`set_spire_backup_place`.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/backup-place``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`BackupPlaceResponse`
            The datastore that holds new backups, or `None` for each shard's own datastore.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/backup-place")

    async def get_spire_datastores(self, spire_id: str) -> list[DatastoreResponse]:
        """Get a spire's datastores, the folders shards are kept in.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/datastores``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        list[:class:`DatastoreResponse`]
            The datastores.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/datastores")

    async def get_spire_ip_options(self, spire_id: str, *, include_auto: bool = False) -> list[SpireIPOptionResponse]:
        """Get the addresses a shard on a spire can bind to.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/ip-options``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        include_auto : :class:`bool`, optional
            If the list should start with AMP's ``"@auto-pool"`` choice or not, by default False.

        Returns
        -------
        list[:class:`SpireIPOptionResponse`]
            The addresses, eg. ``"0.0.0.0"``, ``"127.0.0.1"``, their IPv6 forms ``"::"`` and ``"::1"``, and the spire's
            own.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/ip-options", parameters={"includeAuto": include_auto})

    async def get_spire_port_claims(self, spire_id: str, *, consecutive_ports: int = 1) -> PortClaimsResponse:
        """Get every port held on a spire, by AMP's own services as well as shards, and the lowest free port.

        |coro|

        Endpoint: ``GET /api/networking/spires/{spire_id}/port-claims``

        The call is for picking a free port on the spire, eg. for :meth:`NetworkModule.create_publication`. The reply's
        `freePorts` holds the lowest free port for each protocol.

        A claim is a port that something already holds on the spire, so a new public port on the spire can't use it.
        The claims are:

        - Each port of a publication.
        - Each port of a shard routed through a gateway.
        - The ports of AMP's own services, eg. the panel, SFTP and the tunnels.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        consecutive_ports : :class:`int`, optional
            How many free ports in a row each number in `freePorts` has to start, by default 1 for a single port.
            - Ask with 10 to place a shard port whose `range` is 10.

        Returns
        -------
        :class:`PortClaimsResponse`
            The ports and what holds each one, and the lowest free port for each protocol.

        """
        path: str = f"/api/networking/spires/{spire_id}/port-claims"
        return await self._request(method="GET", path=path, parameters={"range": consecutive_ports})

    async def get_spire_ports(self, spire_id: str) -> list[SpirePortResponse]:
        """Get the ports a spire's shards use.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/ports``

        A port of a shard the logged in user can't view is listed too, without the shard's ID and names, see
        :class:`SpirePortResponse`.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        list[:class:`SpirePortResponse`]
            The ports, empty with no shards.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/ports")

    async def get_spire_settings_manifest(self, spire_id: str) -> SettingsManifestResponse:
        """Get a spire's settings with their current values.

        |coro|

        Endpoint: ``GET /api/settings/spire/{spire_id}/manifest``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`SettingsManifestResponse`
            The settings and their values. A spire's settings have no actions.

        """
        return await self._request(method="GET", path=f"/api/settings/spire/{spire_id}/manifest")

    async def get_spire_startup(self, spire_id: str) -> list[SpireStartupResponse]:
        """Get the order a spire starts its shards in when it boots.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/startup``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        list[:class:`SpireStartupResponse`]
            The shards, in their start order.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/startup")

    async def get_spire_state(self, spire_id: str) -> SpireStatus:
        """Get a spire's live load and the machine it runs on, as a :class:`SpireStatus`.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/state``

        The call leaves :attr:`Spire.state` as it is.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
            - An unknown ID gets a :class:`SpireStatus` whose :attr:`SpireStatus.online` reads `False`, without an error,
              so check the ID against :meth:`Panel.get_spires` first.

        Returns
        -------
        :class:`SpireStatus`
            The spire's load, memory, network and machine details.

        """
        result: dict[str, Any] = await self._request(method="GET", path=f"/api/spires/{spire_id}/state")
        return SpireStatus(data=result)

    async def get_spire_usage(self, spire_id: str) -> Optional[SpireUsageResponse]:
        """Get a spire's disk use per datastore, from its last scan.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/usage``

        A shard the logged in user can't view is left out of each datastore's list of shards, but counted in the
        datastore's totals.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        Union[:class:`SpireUsageResponse`, None]
            The disk use, `None` before the first scan. The web panel reads a 204 that way, and a spire scans when it
            starts.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/usage")

    async def get_spire_usage_interval(self, spire_id: str) -> SpireUsageIntervalResponse:
        """Get how often a spire measures its disk use.

        |coro|

        Endpoint: ``GET /api/spires/{spire_id}/usage/interval``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`SpireUsageIntervalResponse`
            The interval in minutes, 5 by default, as the spire applies it: AMP keeps it in the range it supports.

        """
        return await self._request(method="GET", path=f"/api/spires/{spire_id}/usage/interval")

    async def import_spire_servers(
        self,
        spire_id: str,
        items: list[SpireImportItem],
        *,
        enter_other_volumes: bool = False,
    ) -> SpireImportResponse:
        """Import game servers from other panels into a spire as shards.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/import``

        AMP answers at once (202), and a ``"ServerImport"`` running task does the import, see
        :meth:`TaskModule.get_running_tasks`. The task has a sub-task for each server. Each sub-task's `targetId`
        becomes the new shard's ID. A server that fails shows in its sub-task, because this call answers before the
        import runs. :meth:`ShardModule.get_shard_import` then has what the import brought across.

        .. warning::
            AMP doesn't stop the same folder being imported twice, and its scan and preflight don't mark it as done.
            A successful import's task can also stay unfinished at 100% for minutes, and can't be dismissed until then.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        items : list[:class:`SpireImportItem`]
            The servers to import, from :meth:`scan_spire_imports`.
        enter_other_volumes : :class:`bool`, optional
            If AMP copies a disk mounted inside a server's folder or not, eg. a second disk holding its worlds, by
            default False.
            - With `False`, AMP stops at the mounted disk.

        Returns
        -------
        :class:`SpireImportResponse`
            The running task's `taskId`.

        """
        data: SpireImportRequest = {"items": items, "enterOtherVolumes": enter_other_volumes}
        return await self._request(method="POST", path=f"/api/spires/{spire_id}/import", data=data)

    async def preflight_spire_import(
        self,
        spire_id: str,
        items: list[SpireImportItem],
        *,
        enter_other_volumes: bool = False,
    ) -> SpireImportPreflightResponse:
        """Check game servers can be imported into a spire, before :meth:`import_spire_servers`.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/import/preflight``

        Check the reply's `blocked` before :meth:`import_spire_servers`. A blocked path sent to
        :meth:`import_spire_servers` raises no error, and fails later in the path's sub-task of the import's task, from
        AMP's docs and not seen live.

        - A path AMP can't use is listed in `blocked`.
        - An empty `items` gives an entry in `blocked` too.
        - The preflight doesn't check the `templateSlug`.
        - AMP runs the same check again when the import is sent, so send both calls the same values.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        items : list[:class:`SpireImportItem`]
            The servers to check, from :meth:`scan_spire_imports`.
        enter_other_volumes : :class:`bool`, optional
            If AMP copies a disk mounted inside a server's folder or not, by default False.
            - With `False`, AMP stops at the mounted disk.
            - `enter_other_volumes` changes the space the import needs.

        Returns
        -------
        :class:`SpireImportPreflightResponse`
            Which servers are ready and which are blocked, the space they need, and if the batch can go ahead
            (`canProceed`).

        """
        data: SpireImportRequest = {"items": items, "enterOtherVolumes": enter_other_volumes}
        return await self._request(method="POST", path=f"/api/spires/{spire_id}/import/preflight", data=data)

    async def purge_spire_deleted_shards(self, spire_id: str, datastore_id: str) -> DeletedShardPurgeResponse:
        """Remove for good all deleted shards in a datastore, however long ago each was deleted.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/datastores/{datastore_id}/purge-deleted-shards``

        The web panel calls this "Purge all". Each shard goes with its files and snapshots, the deleted shards the
        logged in user can't view included, see `SpireUsageResponse.hiddenDeleted`. The spire carries on with the work
        after the reply, and the outcome goes to the audit log, see :meth:`AuditModule.get_audit_events`.

        - A shard the spire couldn't purge keeps its records and stays listed as deleted.
        - Orphan folders stay, see :meth:`purge_spire_orphan_directories`.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : :class:`str`
            The datastore's ID.

        Returns
        -------
        :class:`DeletedShardPurgeResponse`
            How many shards AMP is purging, 0 when the datastore holds no deleted shard.

        Raises
        ------
        AMPAPIRequestError
            **404** - If the spire has no datastore with that ID `datastore.error.notFound`.\n
            **409** - If a shard's message bus credentials couldn't be revoked, from AMP's docs and not seen live.
            Nothing was purged.\n
            **503** - If the spire didn't answer in time, from AMP's docs and not seen live.

        """
        path: str = f"/api/spires/{spire_id}/datastores/{datastore_id}/purge-deleted-shards"
        return await self._request(method="POST", path=path)

    async def purge_spire_expired_shards(self, spire_id: str) -> DeletedShardPurgeResponse:
        """Remove for good a spire's deleted shards that are past keeping.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/purge-expired-shards``

        AMP keeps a deleted shard for 30 days. A shard deleted less than 30 days ago stays. Use
        :meth:`ShardModule.purge_shard` to purge that shard now. The spire carries on with the work after the reply, and
        the outcome, any shard the spire couldn't purge included, goes to the audit log.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        :class:`DeletedShardPurgeResponse`
            How many shards AMP is purging.

        Raises
        ------
        AMPAPIRequestError
            **409** - If a shard's message bus credentials couldn't be revoked. Nothing was purged.\n
            **503** - If the spire didn't answer in time.

        """
        return await self._request(method="POST", path=f"/api/spires/{spire_id}/purge-expired-shards")

    async def purge_spire_orphan_directories(self, spire_id: str, datastore_id: str) -> SpireUsageResponse:
        """Delete every folder in a datastore that no shard owns.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/datastores/{datastore_id}/purge-orphans``

        AMP measures the disk use again for the reply, so the purge needs no :meth:`rescan_spire_usage` after. A
        datastore with no orphans gets the same reply. The purge skips these folders:

        - A folder AMP can't delete.
        - A deleted shard's folder, see :meth:`ShardModule.purge_shard`.
        - The folders AMP keeps for itself, eg. the backups.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : :class:`str`
            The datastore's ID.

        Returns
        -------
        :class:`SpireUsageResponse`
            The spire's disk use after.

        Raises
        ------
        AMPAPIRequestError
            **409** - If the spire has no datastore with that ID `datastore.error.notFound`.

        """
        return await self._request(method="POST", path=f"/api/spires/{spire_id}/datastores/{datastore_id}/purge-orphans")

    async def purge_spire_orphan_directory(self, spire_id: str, datastore_id: str, name: str) -> SpireUsageResponse:
        """Delete one folder in a datastore that no shard owns.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/datastores/{datastore_id}/purge-orphan``

        This purge removes the copy a move leaves behind, from :meth:`ShardModule.migrate_shard_to_spire` or a move
        between datastores with :meth:`ShardModule.start_shard_migration`. Call it on the old spire and datastore, with
        the shard's `workingDirName` as `name`. The orphan is only listed once the spire's disk use is measured again,
        see :meth:`rescan_spire_usage`.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : :class:`str`
            The datastore's ID.
        name : :class:`str`
            The folder to delete: the `name` of an ``"Orphan"`` entry from :meth:`get_spire_usage`.
            - One folder's bare name, as the entry gives it.

        Returns
        -------
        :class:`SpireUsageResponse`
            The spire's disk use after.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `name` is a path.\n
            **400** - If `name` is a shard's folder, a deleted shard's folder too. See :meth:`ShardModule.purge_shard`.\n
            **400** - If `name` is a folder AMP keeps for itself, eg. the backups.\n
            **409** - If the datastore has no folder by that name, eg. the folder was purged already
            `datastore.error.purgeMissing`.

        """
        path: str = f"/api/spires/{spire_id}/datastores/{datastore_id}/purge-orphan"
        return await self._request(method="POST", path=path, data={"name": name})

    async def rescan_spire_usage(self, spire_id: str) -> Optional[SpireUsageResponse]:
        """Measure a spire's disk use now.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/usage/rescan``

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.

        Returns
        -------
        Union[:class:`SpireUsageResponse`, None]
            The disk use per datastore, `None` for a 204, which the web panel allows for here too.

        """
        return await self._request(method="POST", path=f"/api/spires/{spire_id}/usage/rescan")

    async def scan_spire_imports(
        self,
        spire_id: str,
        roots: Optional[list[str]] = None,
        *,
        automatic: bool = False,
    ) -> SpireImportScanResponse:
        """Look for game servers from other panels on a spire, eg. Pterodactyl, LinuxGSM or AMP 2.

        |coro|

        Endpoint: ``POST /api/spires/{spire_id}/import/scan``

        .. note::
            With `automatic`, AMP only looks in its own fixed list of other panels' folders (Pterodactyl, Pelican,
            PufferPanel, Crafty, Multicraft, GameAP, Docker volumes). LinuxGSM's folders aren't on that list, so they
            must be listed in `AllowedImportRoots` in the spire's ``/etc/amp3/sysagent.conf`` like any other folder.
            A folder missing from that list comes back in the reply's `unreadable`. As of AMP 3.0.0 the agent can't see
            under ``/home`` at all, even when it's allowed.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        roots : Union[list[:class:`str`], None], optional
            The folders to look in, by default None for no folders.
            - Needed unless `automatic` is True, as AMP then picks the folders itself and ignores the list.
        automatic : :class:`bool`, optional
            If AMP should pick the folders itself or not, by default False.

        Returns
        -------
        :class:`SpireImportScanResponse`
            What AMP found.

        Raises
        ------
        AMPAPIRequestError
            **400** - If `roots` is empty and `automatic` is False `import.error.noRoots`.

        """
        # AMP's body always carries `roots`, so no folders is sent as an empty list.
        data: SpireImportScanRequest = {"roots": roots if roots is not None else []}

        if automatic is True:
            data["automatic"] = True

        return await self._request(method="POST", path=f"/api/spires/{spire_id}/import/scan", data=data)

    async def set_spire_backup_place(self, spire_id: str, datastore_id: Optional[str]) -> BackupPlaceResponse:
        """Set where a spire stores new backups, for all shards on the spire.

        |coro|

        Endpoint: ``PUT /api/spires/{spire_id}/backup-place``

        A backup taken before stays where it was written, and restores from there. While a datastore is the backup
        place, AMP refuses to disable or remove the datastore.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : Union[:class:`str`, None]
            The ID of an enabled datastore on the spire, see :meth:`get_spire_datastores`.
            - `None` stores each shard's backups on the shard's own datastore, AMP's default.

        Returns
        -------
        :class:`BackupPlaceResponse`
            The place as AMP saved it.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the spire has no datastore with the ID `datastore_id`, eg. another spire's datastore
            `datastore.error.notFound`.\n
            **400** - If `datastore_id` is a disabled datastore `datastore.error.notFound`, from AMP's docs and not seen
            live.

        """
        return await self._request(method="PUT", path=f"/api/spires/{spire_id}/backup-place", data={"datastoreId": datastore_id})

    async def set_spire_settings(self, spire_id: str, values: SettingValues) -> None:
        """Change some of a spire's settings.

        |coro|

        Endpoint: ``POST /api/settings/spire/{spire_id}/values``

        AMP answers 204. To read the settings back, use :meth:`get_spire_settings_manifest`, which carries them in its
        `values`.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        values : :class:`SettingValues`
            Each setting's `fieldName` from :meth:`get_spire_settings_manifest` to its new value, a string like the
            manifest's values. eg. ``{"spire.publicHost": "amp.example.com"}`` lets the spire front a publication or a
            gateway through it: it reads `isPubliclyRoutable` `True` at once.

        Raises
        ------
        AMPAPIRequestError
            **400** - If the spire has no setting with that name `settings.error.unknownNode`.

        """
        await self._request(method="POST", path=f"/api/settings/spire/{spire_id}/values", data=values)

    async def set_spire_startup(self, spire_id: str, entries: list[SpireStartupEntry]) -> list[SpireStartupResponse]:
        """Set the order a spire starts its shards in when it boots, and which ones start.

        |coro|

        Endpoint: ``PUT /api/spires/{spire_id}/startup``

        .. note::
            Only the shards sent change: each one's place in the list becomes its `order`, and the rest keep theirs.
            An empty list changes nothing, so take a shard off by sending it with `startOnBoot` `False`. AMP drops a
            shard ID it doesn't know.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        entries : list[:class:`SpireStartupEntry`]
            The shards in the order they start, eg. ``[{"shardId": "...", "startOnBoot": True}]``.

        Returns
        -------
        list[:class:`SpireStartupResponse`]
            What AMP saved for each shard in `entries`. The list leaves out the other shards.
            - :meth:`get_spire_startup` returns the whole start order.

        """
        return await self._request(method="PUT", path=f"/api/spires/{spire_id}/startup", data=entries)

    async def set_spire_usage_interval(self, spire_id: str, minutes: int) -> SpireStorageResponse:
        """Set how often a spire measures its disk use.

        |coro|

        Endpoint: ``PUT /api/spires/{spire_id}/usage/interval``

        A scan reads every file in every datastore, so the right interval depends on the disks. It is also how late a
        shard over its disk limit can be noticed. The spire takes it at its next report.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        minutes : :class:`int`
            The interval in minutes. AMP turns 0 into 1.

        Returns
        -------
        :class:`SpireStorageResponse`
            The spire's storage settings, the new interval included.

        """
        return await self._request(method="PUT", path=f"/api/spires/{spire_id}/usage/interval", data={"minutes": minutes})

    async def update_spire_datastore(
        self,
        spire_id: str,
        datastore_id: str,
        *,
        name: Optional[str] = None,
        path: Optional[str] = None,
        is_default: Optional[bool] = None,
        enabled: Optional[bool] = None,
        soft_limit_mb: Optional[int] = None,
        tags: Optional[list[str]] = None,
    ) -> list[DatastoreResponse]:
        """Change one of a spire's datastores. Anything left as `None` stays as it is.

        |coro|

        Endpoints: ``GET /api/spires/{spire_id}/datastores`` for the datastore as it is, then
        ``POST /api/spires/{spire_id}/datastores``

        AMP replaces the whole datastore on the POST, eg. a `softLimitMb` left out goes back to 0 and `tags` to empty,
        so we read the datastore first and send the rest of it back as it was. Two calls at once on one datastore can
        still undo each other.

        Parameters
        ----------
        spire_id : :class:`str`
            The spire's ID.
        datastore_id : :class:`str`
            The datastore's ID.
        name : Union[:class:`str`, None], optional
            The datastore's name, by default None.
        path : Union[:class:`str`, None], optional
            The folder on the spire, by default None.
        is_default : Union[:class:`bool`, None], optional
            If new shards go here or not, by default None.
        enabled : Union[:class:`bool`, None], optional
            If new shards can be put here or not, by default None.
        soft_limit_mb : Union[:class:`int`, None], optional
            The use in MB at which AMP stops putting new shards here, 0 for no limit, by default None.
        tags : Union[list[:class:`str`], None], optional
            The datastore's labels, by default None. They replace the old ones, so keep any AMP added, eg. ``"HDD"``.

        Returns
        -------
        list[:class:`DatastoreResponse`]
            Every datastore on the spire.

        Raises
        ------
        ValueError
            If the spire has no datastore with that ID, before anything is changed. The library refuses the ID, as
            AMP would make a new datastore with that ID instead of an error.
        AMPAPIRequestError
            **409** - If `enabled` is `False` and shards live in the datastore, deleted shards included
            `datastore.error.inUse`. The error's `params` holds the shard `count` as a string.\n
            **409** - If `enabled` is `False` and the datastore is where the spire stores new backups
            `datastore.error.backupPlace`. See :meth:`set_spire_backup_place`.

        """
        datastores: list[DatastoreResponse] = await self.get_spire_datastores(spire_id=spire_id)
        current: Optional[DatastoreResponse] = None
        for datastore in datastores:
            if datastore["id"] == datastore_id:
                current = datastore
                break

        if current is None:
            msg = f"The spire {spire_id} has no datastore {datastore_id}; see SpireModule.get_spire_datastores for its IDs."
            raise ValueError(msg)

        data: DatastoreRequest = {
            "id": datastore_id,
            "name": name if name is not None else current["name"],
            "path": path if path is not None else current["path"],
            "isDefault": is_default if is_default is not None else current["isDefault"],
            "enabled": enabled if enabled is not None else current["enabled"],
            "softLimitMb": soft_limit_mb if soft_limit_mb is not None else current["softLimitMb"],
            "tags": tags if tags is not None else current["tags"],
        }

        return await self._request(method="POST", path=f"/api/spires/{spire_id}/datastores", data=data)
