# AMP API Notes

Developer context for the AMP 3 (6.0.0 beta) branch. AMP 2 support stays on `Refactor`/`developer` (5.x).
- How each finding was reached, version by version, is in the git history of this file and in
  `.local_data/plans/finished/NOTES_history_2026-12-04.md`, with the plans and findings beside it.
- AMP's own bugs are catalogued in `.local_data/amp3/upstream_issues/index.md` (`U1`, `U2`, ...). A comment or
  docstring names the U-number where AMP's behaviour shapes the code.

## Test panels

- `vm3` (`amp3-beta`) is a panel with one spire. `vm4` (`amp3-beta2`) is a second panel, and `vm5` (`amp3-spire`) is
  joined to it as a second spire, for moves and clones between spires. All three run AMP 3.0.5 from the `preview`
  channel. They were rebuilt on 2026-11-26 with `build_vm.py` and `join_spire.py`.
- Logins in the worktree's `.local.ini`: `[VM_AMP3]` (vm3), `[VM_AMP3_B]` (vm4, and vm5 serves vm4's panel API with
  the same login), `[VM_AMP3_SPIRE]` (vm5's VM login). The licence is `[LICENSE] amp3`, and the Steam Web API key
  `[Steam] api_key`.
- vm3's test shard "API Test MC" (`minecraft-java`, left uninstalled) is for the live checks. Don't delete it.
- The licence is the "Beta Preview" grade, 50 Instances, valid to 2027-02-04. One key activates several panels. The
  preview build runs out 2027-01-03 (`HealthStatusResponse.preview`).
- HTTPS for passkeys: Caddy on each panel serves `https://amp3-beta.anime` / `https://amp3-beta2.anime` with its own
  local CA (`tls internal`) and proxies to `127.0.0.1:8443`. AMP has `public-address.publicUrl` set to that address
  and trusts Caddy through `POST /api/https/own-proxy {"address": "127.0.0.1", "apiOnly": false}`. AMP's own
  `POST /api/https/setup` wants Let's Encrypt, which can't reach a LAN VM. A browser needs Caddy's root CA trusted
  (`/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt`) before it will use passkeys there.
- Each panel throttles sign-ins separately, which is the main reason to have two panels.
- A panel restarts once on its first licensing (`phase: "starting"`). A setting checked before it reads `ready` can look
  unapplied.

## Tooling in this worktree

The worktree carries its own copies, all gitignored, so nothing reaches back into the Refactor checkout:
- `.venv`: the main venv's packages plus `cryptography`.
- `.local.ini`: the AMP3 logins live here only.
- `.scripts/vms.py`: the AMP3 VMs only (vm3, vm4, vm5), and only the VM lifecycle (status, start, stop, create,
  remove, refresh-urls). The AMP2 pair is still run from the Refactor checkout.
- `.scripts/amp3/` (`AMP3_VM=vm3|vm4|vm5` picks the panel):
    - `capture.py`: one call, or `--poll=FIELD`, saved to `.responses/<AMP version>/<kind>/`, one file per call (the
      request with secrets redacted, status, kept headers and body).
    - Live checks, each removing what it makes: `session_check.py`, `panel_check.py`, `shard_check.py` (on vm3's test
      shard), `move_check.py` (vm4 and vm5), `datastore_check.py` (vm4), `hub_check.py` and `passkey_check.py` (a
      software passkey). No check covers the invite calls yet.
    - `check_types.py <version>`: every capture of an AMP version against the TypedDicts. Run it after each AMP update.
    - `token_boundary.py <version>`: which routes refuse an access token, against the last version's list. Run it
      after each AMP update, and change the `session_only` calls to match (#3-84p).
    - `spec_diff.py OLD.json NEW.json [--json OUT.json]`: compares two of AMP's OpenAPI documents, eg. in
      `.local_data/amp3/openapi/`. It talks to no panel.
    - `build_vm.py` (a whole AMP3 VM), `join_spire.py` (a new VM joining a panel as a spire), `hook_check.py` (pyright
      as the end-of-turn hook runs it).
- Capture redaction: `capture.py` uses the library's `ampapi.redact` (`session.py`), so the script hides the same
  secrets and public addresses as `Session.capture`. `redact` also blanks a password after a clear label in any
  string, as `teeworlds` prints its rcon password to the console at start. Captures saved before 2026-11-06 ~22:55 UTC
  went through a scrub that redacted twice, so they show `<redacted str len=22>` for some values.
- `.local_data/amp3/`: private files (per-VM tokens, setup codes, Caddy root CAs, the passkey test state, the vetted
  `getamp3.sh`), AMP's OpenAPI documents per version, and the upstream reports (`upstream_issues/`).
- `.local_data/plans/TODO_index.md`: the AMP3 TODO index.

## Library layout

Kat's decisions, from 2026-11-06 on (`.local_data/plans/amp3_exploration/plan.md`, Decisions 4-7, and
`.local_data/plans/finished/module_layout/plan.md`):
- `Session` is the connection: login, renewal, logout, reauth, second factor, the hub token. It holds `accept_invite`
  and `preview_invite` too, as the invitee has no account yet.
- `TokenSession` is the connection for an access token (#3-84h). `Session` and `TokenSession` share `BaseSession`
  (requests, the 503 retries, `capture`, `clean_up`'s close, `get_capabilities`, `get_hub_token`). Public signatures
  say `BaseSession` (#3-85). The aiohttp `ClientSession` argument is `client_session`, so `session` always means ours.
- Each API area is a `...Module` mixin on `Base`, composed into `Panel`, the way 5.x composes `Controller`:
  `AccountModule`, `AnalyticsModule`, `AuditModule`, `CredentialModule`, `EnrollmentModule` (spire enrolments and the
  message bus), `HTTPSModule`, `LicenceModule`, `NetworkModule` (gateways, publications, tunnels, firewall, private
  networks), `PlatformModule`, `ShardModule` (with `Shard`), `SpireModule` (with `Spire`, in `spires.py` to avoid a
  circular import), `TaskModule` and `TemplateModule`. Every module works on its own with a `Session`.
- **A call goes where its target is, not where its route prefix is.** `ShardModule` / `SpireModule` hold only calls
  that take that shard's or spire's ID. The calls over all of the panel's shards or spires (`get_shards`, `get_shard`,
  `create_shard`, `clone_shard`, `get_shards_awaiting_action`, `get_all_shard_endpoints`, `get_spires`, `get_spire`,
  `get_spire_roster`) are `Panel`'s own.
- A module method carries the resource noun and takes IDs (`panel.start_shard(shard_id)`). A `Shard` or `Spire`
  object's method drops both (`shard.start()`) and calls the module method, so no method name has two meanings.
- The `Panel` keeps one `Shard` / `Spire` per ID in plain dicts (`_shards`, `_spires`). A lookup or listing hands back
  the kept object with its data brought up to date. `Spire.get_shards` is the panel's list filtered by `spireId`, as
  AMP has no per-spire route.
    - `Shard._update_data` / `Spire._update_data` is the one place `data` and `display_name` change. A subclass
      overrides it to refresh what it derives. `refresh()` reads either object again.
    - The panel's `purge_shard` and `delete_spire` drop what's gone from the registry, a deleted spire's shards too.
    - `Shard` and `Spire` are equal and hash the same by ID, and sort by `display_name`. The check is
      `isinstance(other, Shard)`, so a `shard_class` subclass and a plain `Shard` agree both ways.
    - The rest of `create_shard`'s reply rides on the `Shard` it returns, read-only: `infra_settings`, `app_config`,
      `port_assignments`, `port_outcomes` and `over_licence_limit`, all `None` on a shard `create_shard` didn't make.
- What a call returns:
    - A TypedDict (`_types/`, one file per area, #3-81), holding only what AMP sends. `_types/` imports nothing from
      `_enums` or `objects.py`, so `typing.get_type_hints` resolves every type. Each file imports the TypedDicts its
      annotations name, at run time for the same reason: `common.py` and `settings.py` hold the shapes several areas
      share and import nothing. A closed set is the plain `str` / `int` with a field doc naming its enum. Request bodies take the enum's value, and the method parameters keep the enum types.
    - An `AMPObject` (`objects.py`) where the reply has the same shape as a hub event, eg. `get_shard_state` gives a
      `ShardStatus`. It is read by attribute only, in snake_case, with the raw dict on `data`. It converts AMP's state
      numbers into the web panel's enums (`_enums.py`), and keeps a number it doesn't know as a plain `int`, so a new
      AMP state can't break a read.
    - An `AMPSettings` object for settings a user reads and then changes: `ShardInfraSettings`, `ShardInfraSaveResult`
      and `Preferences`. See "Settings objects" below.
- Request TypedDicts: `NotRequired[...]` marks a key the library leaves out of the body, `Optional[...]` a key sent as
  `null`, `NotRequired[Optional[...]]` both, and a key always sent with a real value is neither.
- A reply never seen live gets a `# TODO:` above its method naming the index entry, and the method returns `Any`. A
  list only ever seen empty is `list[Any]`. A type taken from AMP's OpenAPI alone carries a `# TODO:` until a capture
  confirms it. A `.. warning::` is kept for behaviour a user must know, eg. a file ACL deny that can't be undone (U24a).
- No per-call `request_params`: the `ClientSession` handed to `Session` already carries SSL, timeouts and proxies.
- A failed call that leaves something behind says so: `AMPAPIUploadError` carries the upload's session and bytes held,
  and an `AMPAPIRequestError` mid-upload or in `clone_shard`'s read-back gains a note naming the session or the copy.

### Settings objects (`AMPSettings`)

- `update_shard_infra(shard_id, settings)`, `Shard.update_infra(settings)` and `update_preferences(preferences)` take an
  object. Each is read from AMP (`from_data`) or made from typed keyword arguments, and an update sends only the fields
  set after it was made, so a setting another program changed since the read stays. The recorded fields are cleared
  once AMP accepts, and kept on a refusal.
- `AMPSettings` is under `typing.dataclass_transform`, so pyright and Pylance build a typed keyword constructor from the
  fields. Each field's class default is `UNSET`, for the type checker only: a field never set raises `AttributeError`.
- Nothing recorded, or only `None` or AMP's own fields, is a `ValueError` before sending. AMP's `shardId`, `tenantId`,
  `updatedAt`, `updatedByUserId` and a save's `clampRefused` are never sent.
- `container_image_override` set to `None` is sent as `""`, as AMP reads `null` as "keep". Any other `None` is left out.
  An enum field takes the member or a plain `str`, and the update sends the member's value.
- `__getattr__` and `__setattr__` sit under `if not TYPE_CHECKING:`, as either one makes pyright accept any attribute
  name, a misspelt one too.
- `Preferences.default()` sends the value the web panel shows for each `null` preference, read from the panel's bundle
  (`.local_data/plans/finished/preferences_default/panel_defaults.md`). It sends `theme=""` and leaves out `locale`
  (the panel reads an empty locale as English), `notifyOnStateChange` and `notifyOnUpdateAvailable` (the panel never
  reads them).
- What each infra field does on a running game is in
  `.local_data/plans/finished/settings_objects/findings/infra_fields.md`. On vm3 a Podman shard's memory and CPU limits
  aren't enforced, as rootless Podman falls back to cgroupfs without a systemd user session for `amp`. That's the
  host's setup, so the docs say only what AMP sets.

## How AMP 3 behaves, where it shapes the code

- REST under `/api/`, JSON bodies, camelCase keys. An Instance is a **shard** and an ADS/Target is a **spire**. AMP's
  routes ignore case, and the library sends every route in lower case.
- AMP's OpenAPI document is served at `/openapi/v1.json` when the panel runs `ASPNETCORE_ENVIRONMENT=Development`, and
  ships beside the binary as `webapi.json`. Its `required` lists only C# `required` members, so it isn't evidence that
  AMP leaves a field out. AMP's webapi binary also carries XML doc comments for every controller, body, enum and reply.
- `Session._send` waits out a 503 whose `code` is `session.storeUnavailable` or `common.error.busUnavailable` (1, 2,
  4, 8, 8 seconds, as the web panel does). Every module call goes through `Session`'s single relogin on a dead session.
- A `bool` in a query is sent as `"true"` / `"false"`, as yarl refuses a `bool`. Calls send their flags every time.
- A bodiless POST sends what the web panel sends: some calls send `{}` (the renew, logout and hub token, task cancels,
  recovery codes, updates, a shard's suspend, unsuspend, disk warning, snapshot restore and schedule run), the rest no
  body at all.
- Downloads come back as `bytes`, held whole in memory, and need the Bearer header. `download_shard_files` uses the zip
  ticket (`POST .../files/zip-ticket`, then `GET .../files/zip?ticket=...` at once).
- Writes that replace a whole record, so the library reads first and keeps what the caller didn't name:
    - A datastore POST carrying an `id` resets every field it isn't sent, and an unknown `id` creates one, so
      `update_spire_datastore` refuses an ID the spire doesn't list. AMP adds the storage medium it detects (eg.
      `"HDD"`) to a datastore's tags.
    - A schedule PUT replaces everything it's sent (a `timeout` of `null` goes back to 30 minutes) and ignores
      `retryPolicy` / `misfirePolicy`.
    - `PUT /api/profile` clears the display name whenever it's left out. The admin's `PUT /api/users/{id}` keeps it for
      `null`, and `""` clears it.
- `PATCH /infra` and the preferences PATCH change only the top-level fields they're sent, and a `null` field keeps its
  value, so a preference can't go back to `None`. A list replaces the stored one. A `{}` PATCH answers 200 and changes
  nothing.
- Chunked uploads (U30): `upload-start` hands back an unfinished upload's session for any start on the same path, AMP
  keeps it 24 hours, and no call cancels it, so `upload_shard_file` refuses to carry on an upload AMP holds part of
  unless `resume=True`. On a remote spire the file at the path is resized as the upload starts, and a failed upload
  leaves it padded with zeros. A short commit is 400 `files.error.uploadIncomplete`, and a chunk to a finished upload
  404 `files.error.uploadSessionGone`.
- Creating a gateway deletes the shard's publications, which CubeCoders say is intended (U31).
- `kill_shard` and `abort_shard_update` answer 202 when there's nothing to kill or abort. The Tasks cancel
  (`cancel_task`) answers 202 for an update and is ignored (U33).
- A panel update's `taskId` can't be followed (U34): watch health and the update status instead, as the web panel
  does. The panel answers nothing for about 8 seconds, and reads `ready` about 23 seconds after the call.
- A running shard updated in place starts again by itself. A port block (`range` over 1) is checked, claimed and
  published whole.
- Deleting a role takes it off its members. Only the logged in user's own role is refused (409
  `access.error.cannotDeleteOwnRole`).
- Player analytics: a shard keeps names, countries, addresses and profiles only with `userSpecificData` on. The avatar
  and skin routes take a Steam avatar hash and a Mojang texture hash, and `connected` is
  `connected/{shard_id}?user=<id>`. A range search (CIDR, prefix, wildcard) answers 500 (U43). A whole address works.
- A platform warning is raised by conditions such as a spire whose IPv6 goes nowhere (`ipv6BlackHoled`). A warning that
  needs action can't be acknowledged (400 `platform.error.warningNotDismissable`).
- A shard waiting on a user is status 110, eg. a `hytale` update waiting for a device sign-in, with the code in the
  running task's `message`.
- Only `minecraft-java` claims sleep among the templates. AMP refuses it on the VMs for starting slower than its 25
  second limit (U18b), and `wake`'s success is unseen.
- Import: the automatic scan looks only in other panels' fixed folders. Any other folder must be in
  `AllowedImportRoots` in the spire's `/etc/amp3/sysagent.conf`, and the agent runs with `ProtectHome=yes`, so it
  can't see `/home`. One unreadable file fails the whole server (U36).
- Container shards with `allow_lan_access` off need `nft` in the shard's image, as AMP runs the filter in a helper
  container from that image (`shards.error.containerLanFilterFailed` otherwise). A spire keeps the image it pulled, so
  one holding a broken build needs a `podman pull` as AMP's `amp` user.

### Spires: joining, removing, moving

Joining (`.scripts/amp3/join_spire.py` runs steps 2 to 4):
1. Open the panel's message bus to other hosts, `POST /api/system/bus/expand`. No call closes it again.
2. The panel issues an enrolment, `POST /api/spires/enrollments {label, expiresInHours, hosts}`, answered with
   `{enrollment, joinBlob}`. `GET /api/spires/enrollments/hosts` lists the addresses it can offer.
3. The new machine is installed without its own first-run setup. Its setup database step takes the blob,
   `POST /api/auth/setup/database {"servers": [], "blob": ...}` (with `X-Setup-Token`), after which its health reads
   `auth.setup.joining.awaitingApproval` with a `fingerprint` to compare.
4. The panel approves, `POST /api/spires/enrollments/{id}/approve`. The enrolment goes `awaitingapproval`, `approved`,
   `redeemed` within a minute, and `GET /api/spires` lists both. `.../deny` instead makes the machine read
   `auth.setup.joining.refused`. The machine takes a new join file without a reinstall.

- Once joined, every spire serves the whole panel API with the panel's accounts. Only `isLocal` differs, as it means
  "the machine that answered this call".
- `DELETE /api/spires/{id}` refuses a spire that holds shards without `force` (409 `spire.error.hasShards`). A machine
  that joins again comes back as a new spire with a new ID.
- The first shard on a new spire waits about 2 minutes while the spire prepares its container image. A clone to another
  spire finishes in seconds and isn't installed yet.
- A move between spires switches the shard over at once and re-allocates its ports. A move within one spire keeps its
  source copy until the datastore's orphan purge runs, which AMP logs on purpose.
- A gateway or a publication through another spire needs that spire's `spire.publicHost` set.

## Live events

The design is Kat's (#3-79, `.local_data/plans/finished/hub_rework/plan.md`, "Revision"). AMP 3.0.4's side is in
`.local_data/plans/finished/hubs_304/findings/hubs_304.md`.
- The `Panel` owns at most one socket per hub (`ShardSocket`, `SpireSocket`, `TasksSocket`, each a `HubConnection`
  subclass). Events go by the ID they carry to the panel's `Shard` or `Spire`, then the spire, then the panel.
- Each listener, stream and `wait_for` is a subscription on a `Shard`, `Spire` or `Panel`, and where it's attached sets
  its scope. `Panel._sync` works out the joins and sockets every subscription needs and matches each socket to them,
  under one lock, so a join goes out with the first subscription and is left after the last.
- Listeners join in the background and log a join AMP refuses. A stream or a `wait_for` raises `AMPAPIHubError`, as
  the caller is waiting on it. Class-level listeners are gone (Kat): a cog adds its listeners in `cog_load`.
- A spire scope follows its shards' moves from the logged in user's `ShardMigration` tasks, and from a shard list read
  again at most every 10 seconds while state frames come. A shard moved while nothing joins it sends no state frame.
- A logout, or a refusal a retry can't fix, ends that hub's streams and `wait_for` calls. Listeners stay, and resume
  after the next login (Kat, 2026-12-05): the `Session` calls its panels' login hooks, held weakly, and each panel
  syncs its sockets and joins again.
- A history stream sorts console lines by `seq`, as AMP's console timestamps don't follow it.
- A `"state"` `wait_for` reads each shard's status over REST once it's listening, and counts the newer of that and the
  held `Shard.state` (#3-83). A held status can be from before the socket last closed, and a stopped shard sends none.
- `Shard.start`, `stop` and `restart` take `wait`, which listens before the call. A `wait_for` made after the call ended
  on the status from before it, live on vm3 (`.local_data/plans/wait_for_status/findings.md`). A start or restart
  counts `running_ready` or `stopped` only after another status, as a running shard keeps sending `running_ready`.
- Live check: `.scripts/amp3/hub_check.py` (`AMP3_VM=vm3|vm4`, `AMP3_MOVE=vm5` for the moves). Offline replay of the
  3.0.4 frames: `.local_data/plans/finished/hub_rework/scripts/offline_check.py`.

What AMP 3.0.4 does:
- `POST /api/auth/hub-token` gives a token that opens one socket, within 60 seconds. It's checked only when the socket
  opens, so an open socket outlives it.
- Three hubs: `/hubs/shard` (`JoinShard` per shard, any number on one socket), `/hubs/spire` (`JoinNetwork`, and
  `JoinSpire` per spire) and `/hubs/tasks` (no join). There are 14 event types, and every shard event names its shard.
- Every shard socket gets every visible shard's state, joined or not. The tasks hub sends only the tasks the logged in
  user started.
- A running shard sends its state every 6 to 9 seconds. A stopped shard sends none, even when a socket opens.
- A failed start can fall back to `stopped` instead of `failed_startup`, eg. a game that exits as it starts. The reason
  (`shards.msg.agentExitedUnexpectedly`) comes in the next state, a moment after the first `stopped`.
- A move drops the shard's joins silently (U29a), so the client joins again when the move ends.
- Events come milliseconds after the REST reply that causes them, so a client subscribes first.

## Sessions

- Login is `POST /api/auth/login` with `{username, password, rememberMe}`, answered with `{token, expiration}`. The
  token is an HS256 JWT sent as `Authorization: Bearer`, lasting 8 hours, or 28 days with `rememberMe`.
- `POST /api/auth/renew` swaps the token for a new one in the same session. The old token keeps working until the
  session ends. The web panel renews at 75% of the lifetime, and `Session` does the same.
- `POST /api/auth/logout` ends one login: every token it was given gets 401. An admin's `POST /api/users/{id}/logout`
  ends all of that user's sessions.
- A login can answer 200 without a token: `{passwordChangeRequired: true, reason: "forced"}`, answered with
  `POST /api/auth/change-expired-password`, or `{passkeyRequired: true}`, answered with
  `POST /api/auth/login/second-factor` and a recovery code. There's no TOTP in AMP 3.
- A wrong password and an unknown user get the same 401 `auth.login.errorInvalid`. Failed sign-ins are throttled per
  client IP (429 `auth.login.errorThrottled`, no `Retry-After`), which also blocks `passkey/begin`.

How `Session` handles them:
- Calls queued on a login that fails all raise that login's error, and none sends the login again, so a wrong password
  doesn't trip the throttle. A later, separate call tries again.
- A renew refused with anything but 401 is a warning, and the renew is tried again a minute later. A 401 renew means
  the session ended, and `Session` logs in again.
- A new login logs out the token it replaces, best effort. `accept_invite` previews the invite for its username, sends
  the session's own password, and keeps the token. A session it already held is logged out once the account exists.
- A reply body that isn't JSON is kept as text, eg. an HTML 502 from a proxy is an `AMPAPIRequestError` with the page
  as its `data`.
- A login finished with `second_factor` can't be made again without a new recovery code. Once AMP ends it, the next call raises
  `AMPAPIPasskeyRequiredError`.

### Access tokens (AMP 3.0.5, #3-84)

- A personal token acts as its maker. A service account (no password, never signs in) acts only through its tokens,
  or over SFTP with a key. A token is sent as `Authorization: Bearer <secret>`, the 51 character secret AMP shows
  once. It works for hub sockets too.
- Renew and logout with a token get 403 `auth.error.tokenBoundary`, and the token keeps working. So `TokenSession`
  never logs in, renews or logs out, and a revoked token's 401 raises as it is.
- AMP refuses every sign-in, credential, invite and token call from a token. The library raises
  `AMPAPITokenSessionError` before sending through `session_only` (`base.py`). The list on 3.0.5 is in
  `.local_data/amp3/token_boundary_3.0.5.json`.
- A service account's token is revoked when its maker loses a permission the account holds. AMP won't make a token
  for a person through `/api/users/{id}/tokens` (`accessTokens.error.personNotMintable`).

### Passkeys and recovery codes

- Passkeys need `public-address.publicUrl` set to an HTTPS domain. `GET /api/auth/capabilities` judges each request by
  the address it came in on (`Eligible`, `OriginMismatch`, `NotConfigured`). The rpId is the public address's host
  name, credentials are discoverable, and user verification is `required`.
- Register: `.../register/begin` gives `{flowId, options}`, then `.../register/complete {flowId, response, name}` gives
  `{passkey, session}`. Sign in: `POST /api/auth/passkey/begin`, then `.../complete {flowId, response, rememberMe}`.
  `passkey/reauth` (204) proves a session like a password `reauth`, and `passkey/abandon` (204) ends a flow.
- Policy (`security.passkeyPolicy`): AMP refuses `Required` until the admin setting it has a passkey. Under `Required`,
  an account with a passkey gets `{passkeyRequired: true}` at password login. An account with no passkey gets a token
  with `amp:scope: "enrol"` (`Session.enrolment_only`).
- Recovery codes: `POST /api/profile/recovery-codes` gives 10 codes, replacing any older set. Each works once at
  `/api/auth/login/second-factor`. A wrong or used one gets 401 `{message, reason: "auth.login.recoveryCodeRejected"}`.
- AMP deletes a passkey whose genuine signature comes with a counter that went backwards
  (`passkeys.error.cloneDetected`). AMP checks the signature first, which keeps anybody without the key from getting a
  passkey deleted.

## Error shapes

AMP 3 answers errors in several shapes, so `AMPAPIRequestError` reads whichever keys are there:
- `{code, params, message}`, AMP's own: `code` is a dotted translation key, eg. `auth.error.reproofRejected`.
- `{message, reason}`, only for a refused recovery code. `reason` holds the dotted key.
- `{errors: [str]}`, eg. a password the policy refuses at setup.
- ASP.NET ProblemDetails `{type, title, status, errors: {Field: [str]}, traceId}` for a malformed body.
- No body at all: 401 (with `WWW-Authenticate`) and 403 (no permission).

An AMP 2 panel answers each AMP 3 route with 200 and `{Title: "Invalid Module", ...}`, as its API is
`/API/<Module>/<Method>`. `Session._send` raises `AMPAPIPanelVersionError` on it, for every request.

## First-run setup

Done through the API with the setup code from `/opt/cubecoders/amp3/data/setup-token.txt` sent as `X-Setup-Token`:
`GET /api/auth/setup/code`, `POST /api/auth/setup/database/provision`, `POST /api/auth/setup/admin` (returns the first
token), then `POST /api/licence` with `{key, terms}`. `POST /api/licence/query` checks a key without using it. The
privacy, network and HTTPS steps are browser-only and optional.

## Breaking changes in the 6.0.0 betas

Told here, as this branch has no `docs/upgrading.rst`. Each follows AMP's own names (Kat's #3-65o).
- An `AMPObject` is read by attribute only: `state["status"]` is now `state.status`. A TypedDict reply is still read by
  key.
- `create_gateway` and `create_publication` take every parameter by keyword.
- The infra and preference updates take an `AMPSettings` object only. `set_shard_infra` and `Shard.set_infra` are gone.
- The audit calls' `origin`, `min_severity` and `sort` take `AuditOrigin`, `AuditSeverity` and `AuditSort` members.
- `Snapshot.failure_reason` is now `failure`, and `ScheduleExecution.error_message` is now `error`, each a
  `CodedErrorResponse` or `None`. `ScheduleStepOutcome.detail` and `ScheduleStatus.lastError` are a
  `CodedErrorResponse` too.
- `SpireImportReadyItem.unavailableReason` is now `unavailable`, its `liveness` a list of `CodedErrorResponse`, and
  `SpireImportBlockedItem.detail` a `CodedErrorResponse`. `SpireImportLiveness` is gone.
- `TemplateMetadata.arch` and `HTTPSCheck.detail` are gone.
- `get_spire_port_claims` and `Spire.get_port_claims` return a `PortClaimsResponse` (`claims`, `freePorts`).
- `SpireEnrollmentResponse.entryNodeBlockedPort` is now `entryNodePortBlocked`, a `CodedErrorResponse` or `None`.
- `FirewallStatus.advisories` holds `NetworkAdvisory` dicts, where it held strings.
- `SpireExpiredPurgeResponse` is renamed `DeletedShardPurgeResponse`.
- `HTTPSCheck.state` is AMP's name for the state (eg. `"Done"`), read with `HTTPSCheckState`.
- `update_shard` always sends `thenStart`, `false` by default.
- AMP 3.0.5 sends sizes in bytes (#3-84k): `Snapshot.size_bytes` and `uncompressed_bytes`, `DatastoreUsage`'s
  `totalUsedBytes`, `driveFreeBytes` and `driveTotalBytes`, and `sizeBytes` on `ShardUsage` and `HiddenDeletedShards`.
- `ShardSFTPResponse.hostKeyFingerprint` is now `hostKeys`, a list of `SftpHostKeyFingerprint`.
- The hubs shipped in no beta before #3-79 (`MANIFEST.in` left `hubs.py` out), so their rework breaks nothing released.
- Nested records in the event objects are objects too, eg. `task.principal.user_id`. `RunningTask.action_id`,
  `causation_action_id` and `correlation_id` hold the ID alone. `SpirePresence.spire` is the panel's `Spire`.

## Releases: the AMP 2 and AMP 3 lines (Kat, 2026-11-23)

Both lines publish as `cc-ampapi` on PyPI: 5.x for AMP 2 (`main`, then a `5.x` branch), 6.x for AMP 3 (AMP3-beta).
Nothing in `pyproject.toml` picks the line. A user picks it with the version they ask pip for.
- A version with `b` in it (`6.0.0b6`) is a pre-release. `pip install cc-ampapi` skips it, so the betas can be on
  PyPI while the default install stays 5.x. A beta is installed with `pip install --pre cc-ampapi` or
  `cc-ampapi==6.0.0b6`.
- Once 6.0.0 is out, the default install is AMP 3. AMP 2 users pin `cc-ampapi~=5.0` (`>=5.0, <6.0`). The README and
  the 6.0.0 release notes say so.
- A 5.x fix after 6.0.0 is released from the 5.x branch as 5.0.1, etc. PyPI takes an older line's version at any time,
  and the `~=5.0` pin picks it up.
- Each line raises a clear error on the other line's panel: #3-69 here, 5.x #47 on the AMP 2 line.
- One package name means AMP 2 and AMP 3 can't be driven from one program. Two names would allow it, at the cost of
  splitting the users and the docs, so it waits until someone needs it.

Publishing a beta (#3-70): `.github/workflows/build.yml` publishes on any published GitHub release, from the commit
the release's tag points at, with PyPI's trusted publishing (environment `release`), so AMP3-beta needs no new setup.
1. Bump `__version__` and `version_info` (eg. `6.0.0b6`) and commit.
2. Push AMP3-beta (`git push origin AMP3-beta`).
3. On GitHub, draft a release with a new tag (eg. `v6.0.0b6`) targeting AMP3-beta, and tick "Set as a pre-release".
   Publishing it runs the build and the upload. pip treats it as a beta from the `b` in the version, whatever the
   tick says. The tick keeps GitHub's "latest release" on the 5.x line.
4. Check `pip install --pre cc-ampapi` in a scratch venv.

The order:
- 5.0.0 from `main` first.
- Then the 6.0.0 betas from AMP3-beta.
- At AMP 3's release, 6.0.0 final, and the AMP 3 line becomes `main`, and the AMP 2 line moves to a `5.x` branch.

The switch happens at 6.0.0 final (Kat, 2026-12-05, #3-82). Waiting for AMP 2's retirement instead would leave the default install on the AMP 2 line for as long as CubeCoders keeps AMP 2 alive. Until 6.0.0, AMP 3 stays
on AMP3-beta and AMP 2 on `developer` / `main`. One branch can't carry both, as one package name can't hold two lines
without splitting the imports.
1. Branch `5.x` from `main` (and from `developer`, if it holds unreleased 5.x work). AMP 2 fixes ship from `5.x` as
   5.0.2 and on, and the `cc-ampapi~=5.0` pin picks them up.
2. Merge AMP3-beta into `developer` as one merge commit that takes AMP3-beta's files whole. AMP3-beta shares no commit
   with `developer` (it started fresh, with no AMP 2 code), so the merge needs `--allow-unrelated-histories`. Both
   histories stay, and nothing is force pushed.
   - `git merge --allow-unrelated-histories --no-commit AMP3-beta`, then `git read-tree -u --reset AMP3-beta`, then
     commit.
3. Before that merge is pushed, give `CHANGELOG.md` a `# Version -` header (#3-76). `changelog.yml` runs on every push
   to `developer` and needs one.
4. Open the pull request from `developer` to `main` as usual, then release 6.0.0 from `main`.
5. When AMP 2 is retired, `5.x` stops taking commits and is archived. Nothing else changes.
