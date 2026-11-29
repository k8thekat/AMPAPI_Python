# AMP API TODO

A small todo list local to the project.
Items carry a stable number (#N) for reference; `.local_data/plans/todo_index.md` tracks their type and status.


## ampapi/adsmodule.py

---


## ampapi/instance.py

---

## ampapi/base.py

---

## ampapi/core.py

---

## ampapi/analytics.py

---

## ampapi/filemanager.py, filebackup.py, emailsender.py, minecraft.py

---

## ampapi/modules.py

---

## ampapi/util.py

---

## Docs

---

## neko_devkit
Moving onto Kat's shared dev library, one repo per batch (Claude_Tools #5.4). The steps are in neko_devkit's README.

---

- (#48) Move onto neko_devkit, after GarlandToolsAPI_wrapper proves the pattern.
    - (#48.4) Run `neko-secrets` before the push, so the changelog workflow can install neko_devkit, then check its
      first run.

## Issues

---

- N/A

## Improvements/Suggestions

---

- (#17) Offer orjson as an optional extra (`ampapi[speed]`) for `_response_handler`'s JSON decode.
- (#12) Store plugin (17 endpoints) and Webhook plugin (`trigger_webhook_event`) have no wrapper module.
