# Missing Endpoint Implementations

## ads_module -> [adsmodule.py](../../ampapi/adsmodule.py)

- Spec endpoints : 68
- Implemented    : 66
- Skipped        : 2
- Missing        : 0

Left out on purpose:

- `create_local_instance`: Removed in 5.0.0. AMP answers a null reference to every Instance shape sent.
- `servers`: AMP's proxy route. The library calls through it as `ADSModule/Servers/<ID>/API/...`.

## analytics_plugin -> [analytics.py](../../ampapi/analytics.py)

- Spec endpoints : 2
- Implemented    : 2
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## core -> [core.py](../../ampapi/core.py)

- Spec endpoints : 99
- Implemented    : 99
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## email_sender_plugin -> [emailsender.py](../../ampapi/emailsender.py)

- Spec endpoints : 1
- Implemented    : 1
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## file_manager_plugin -> [filemanager.py](../../ampapi/filemanager.py)

- Spec endpoints : 21
- Implemented    : 19
- Skipped        : 2
- Missing        : 0

Left out on purpose:

- `append_file_chunk`: Removed in 5.0.0. AMP creates no file and appends to none.
- `dummy`: A placeholder. It takes nothing and returns nothing.

## generic_module -> [generic.py](../../ampapi/generic.py)

- Spec endpoints : 5
- Implemented    : 5
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## local_file_backup_plugin -> [filebackup.py](../../ampapi/filebackup.py)

- Spec endpoints : 10
- Implemented    : 10
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## minecraft_module -> [minecraft.py](../../ampapi/minecraft.py)

- Spec endpoints : 24
- Implemented    : 24
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

## steamcmdplugin -> [steamcmd.py](../../ampapi/steamcmd.py)

- Spec endpoints : 3
- Implemented    : 3
- Skipped        : 0
- Missing        : 0

_All endpoints implemented._

