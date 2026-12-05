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

# The TypedDicts of AMP's replies and request bodies, one file per area.
from . import (
    accounts,
    analytics,
    audit,
    common,
    credentials,
    enrollments,
    https,
    licence,
    networking,
    platform,
    session,
    settings,
    setup,
    shards,
    spires,
    tasks,
    templates,
)
from .accounts import *
from .analytics import *
from .audit import *
from .common import *
from .credentials import *
from .enrollments import *
from .https import *
from .licence import *
from .networking import *
from .platform import *
from .session import *
from .settings import *
from .setup import *
from .shards import *
from .spires import *
from .tasks import *
from .templates import *

# Typed, as pyright stops inferring a tuple's items past 256 of them
__all__: tuple[str, ...] = ()
__all__ += accounts.__all__
__all__ += analytics.__all__
__all__ += audit.__all__
__all__ += common.__all__
__all__ += credentials.__all__
__all__ += enrollments.__all__
__all__ += https.__all__
__all__ += licence.__all__
__all__ += networking.__all__
__all__ += platform.__all__
__all__ += session.__all__
__all__ += settings.__all__
__all__ += setup.__all__
__all__ += shards.__all__
__all__ += spires.__all__
__all__ += tasks.__all__
__all__ += templates.__all__
