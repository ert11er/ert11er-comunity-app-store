

\## Adding or updating an app



1\. Create a folder `mathieu-<name>/` with `umbrel-app.yml` and `docker-compose.yml`.

2\. Model the packaging on the official apps (https://github.com/getumbrel/umbrel-apps)

&#x20;  and, for third-party images, on dennysubke/dennys-umbrel-app-store (a large,

&#x20;  well-maintained community store with 200+ apps to copy conventions from).

3\. Wire it into Renovate: a `# renovate: datasource=docker depName=<image>` line right

&#x20;  above `version:` in `umbrel-app.yml`, and a

&#x20;  `{ "matchPackageNames": \["<image>"], "commitMessageTopic": "<Name>" }` entry in

&#x20;  `renovate.json` `packageRules` (alphabetical by topic). CI (`validate\_apps.py`) fails

&#x20;  when the annotation has no matching rule.

4\. Add or update its flow in `.claude/skills/verify-app/flows/<app-id>.yml` and verify it

&#x20;  end to end with the `verify-app` skill (see "Verifying on a test umbrelOS").

5\. Run `python3 .github/scripts/validate\_apps.py`, then commit and push. Only commit/push

&#x20;  when the user asks.



\### docker-compose.yml conventions



\- Always front the app with an `app\_proxy` service:

&#x20; ```yaml

&#x20; services:

&#x20;   app\_proxy:

&#x20;     environment:

&#x20;       APP\_HOST: mathieu-<name>\_<service>\_1   # <app-id>\_<service-name>\_1

&#x20;       APP\_PORT: <the app's internal port>

&#x20;   <service>:

&#x20;     image: <image>@sha256:<digest>           # pin by digest for reproducibility

&#x20;     restart: on-failure

&#x20; ```

\- Persist app data under `${APP\_DATA\_DIR}/data/...`.

&#x20; Umbrel owns this path as uid/gid \*\*1000\*\*.

\- Shared Umbrel storage is mounted as `${UMBREL\_ROOT}/data/storage/downloads:/downloads`.

&#x20; Keep that path literally: umbrelOS rewrites it to `${UMBREL\_ROOT}/home/Downloads`

&#x20; when it patches the compose at install, and older umbrelOS versions still expect

&#x20; the old path. Hardcoding `home/Downloads` breaks installs on umbrelOS 1.x — Docker

&#x20; creates a root-owned empty dir and the container gets permission denied.

&#x20; The \*arr containers expose it internally as `/downloads` (root folders

&#x20; `/downloads/movies`, `/downloads/shows`); match that container path so file

&#x20; paths line up. Mount read-only when the app only needs to read.

\- For images that use linuxserver-style `PUID`/`PGID`, set both to `1000` so the

&#x20; container's user matches Umbrel's data ownership.

\- Set `TZ` to `Etc/UTC` (like the official apps), never a personal timezone.

\- \*\*Do not add `cap\_drop`, `security\_opt: no-new-privileges`, or similar hardening

&#x20; flags\*\* unless you have verified the image tolerates them. Many images start as

&#x20; root and drop privileges via `gosu`/`su-exec` + `chown`, which needs

&#x20; CAP\_SETUID/CAP\_SETGID/CAP\_CHOWN. Dropping caps makes such entrypoints fail and

&#x20; the container exits — then `app\_proxy` logs `The address '<id>\_<svc>\_1' cannot

&#x20; be found`. Umbrel provides isolation itself; these flags are not expected.



\### Headless apps (no web UI)



`app\_proxy` \*\*requires\*\* a TCP port to proxy — an app with no listening port

never becomes reachable and the tile can't be opened. The official store's

pattern (see `flaresolverr`) is to add a tiny \*\*status web sidecar\*\* as the

`app\_proxy` target and run the headless worker as a separate service: e.g. an

`nginx:alpine` `web` service serving a small static status page (written inline

via `command:`), with `app\_proxy` pointing at it and the `server` worker running

alongside. Headless apps that need per-user config (API keys) expose it as

`environment:` settings in `umbrel-app.yml`, filled in from the app's settings in umbrelOS;

document this in the listing.

(This store previously shipped `mathieu-decluttarr` this way; it was removed.)



\### Wiring to other apps: left to the user



No auto-wiring. Apps of this store never read another app's API key, token or files, never write

into another app's data, and never run scripts in compose that call APIs or write configs to

connect apps together (no `exports.sh` key grepping, no one-shot `autoconfig`/`init` services).

The user connects apps in each app's own UI, the way upstream intends. (The official

Radarr/Sonarr/Lidarr/Prowlarr wire themselves through `getumbrel/media-app-configurator`; that's

theirs, not ours.)



\- In the listing's setup instructions, say where to connect each app and give the address of the

&#x20; Umbrel App Store app (`http://radarr\_server\_1:7878`) and where its API key is.

\- An app with no UI for it (headless, env-only: Labelarr, Unpackerr) exposes the

&#x20; settings as `environment:` in `umbrel-app.yml`. umbreld only injects the values the user

&#x20; saved (`default:` just pre-fills the form), so keep a working default in compose (a URL,

&#x20; `USE\_RADARR: "false"`); a saved setting overrides it.

\- A static seeded config file (Soularr's config.ini, cross-seed's config.js) may carry Umbrel

&#x20; hostnames as defaults, but never keys.

\- umbrelOS's settings form can't copy text from a listing: never make the user type an Umbrel

&#x20; address. In settings, the Umbrel URL is the compose default (and the manifest `default:`, shown

&#x20; as placeholder), so only the key is pasted; an app that needs no key and must stay off until

&#x20; chosen gets a one-option `options:` picker. For apps configured in their own UI, the listing

&#x20; links the README's "Connecting apps" table (addresses to copy); keep that table up to date.



Cross-app networking works via `<other-app-id>\_<service>\_1` hostnames (e.g.

`radarr\_server\_1:7878`, `sonarr\_server\_1:8989`) — the official \*arr apps rely on

this too.



\### umbrel-app.yml conventions



\- Every manifest declares `storage:` / `dataRoot: data` right after `id:`. This is

&#x20; the umbrelOS 2.0 opt-in that lets users move an app's data to external storage,

&#x20; and it makes umbrelOS create the `${APP\_DATA\_DIR}/data/...` bind-mount sources

&#x20; before start. That does not make them writable for an image that runs as 1000

&#x20; (Maintainerr, slskd, Posterizarr): ship a `data/<dir>/.gitkeep` so the folder

&#x20; exists, owned by 1000, from install.

\- `folderAccess:` (optional) declares user-pickable folders in the umbrelOS 2.0 UI.

&#x20; Not needed for a plain `/downloads` mount — umbrelOS auto-generates a slot for any

&#x20; compose mount under Downloads. Add it only for extra folders or a custom note.

\- `environment:` (optional) exposes env vars users can edit from the app settings UI.

\- App updates only copy `docker-compose.yml`, `exports.sh`, `\*.template`, `torrc`,

&#x20; `hooks` and `umbrel-app.yml` — any other shipped file (scripts, `data/…`) is

&#x20; only laid down at install and never refreshed or overwritten afterwards.

\- When a change needs to reach existing installs, bump `version` with a `-patch.N`

&#x20; suffix (e.g. `0.26.0-patch.1`) — Renovate replaces the whole string on the next

&#x20; image bump. Any image change (a sidecar digest like `nginx:alpine`, a

&#x20; `latest@digest` refresh) needs one: CI fails a PR that changes an app's images

&#x20; and leaves its `version` as it was.



\- `id` must equal the folder name and start with `mathieu-`.

\- Pick a real `icon` URL and, ideally, `gallery` images.

\- Gallery images live \*\*in this repo\*\* as `<app-id>/gallery-N.jpg`, \*\*1440×900 JPG\*\*,

&#x20; referenced by their `raw.githubusercontent.com/.../master/<app-id>/gallery-N.jpg`

&#x20; URL — never hotlink upstream (URLs move, Git LFS / hashed site assets break).

&#x20; Source them from upstream screenshots (README, docs site), or, when there are

&#x20; none, from the `verify-app` flow's screenshots of the set-up app. Resize to

&#x20; 1440 wide, then crop the top 900 px or pad with the edge colour. Use

&#x20; `gallery: \[]` only when the app has no UI worth showing (headless, MCP-only).

\- The `icon.png` \*\*must have a solid (non-transparent) background\*\* — a

&#x20; transparent icon shows the tile background through its corners on umbrelOS and

&#x20; looks broken. If the upstream logo has alpha, composite it onto a solid

&#x20; background (e.g. dark slate `#23262F`) before committing:

&#x20; ```sh

&#x20; python3 - <<'PY'

&#x20; from PIL import Image

&#x20; fg = Image.open("mathieu-<name>/icon.png").convert("RGBA")

&#x20; bg = Image.new("RGBA", fg.size, (35, 38, 47, 255))

&#x20; bg.alpha\_composite(fg)

&#x20; bg.convert("RGB").save("mathieu-<name>/icon.png", "PNG")

&#x20; PY

&#x20; ```

\- Declare `permissions` the app needs (e.g. `STORAGE\_DOWNLOADS`). For hardware

&#x20; transcoding declare `GPU`: umbrelOS adds the DRI/NVIDIA devices and the

&#x20; render/video groups when the host has a GPU. Never map `/dev/dri` in `devices:`,

&#x20; umbrelOS 2.0 strips it and older versions fail to start without a GPU.

\- `port` is the \*\*host\*\* port Umbrel binds for the app — it must be unique across

&#x20; installed apps, including the official store's (CI only checks this store's own), and not a system port. \*\*Never use 80/443\*\* (taken by umbrelOS →

&#x20; install fails with `failed to bind host port ... address already in use`). Pick

&#x20; a free high port; it's independent of the container's internal `APP\_PORT`.



\## Home screen widgets



umbrelOS shows up to 3 widgets on its home screen. An app declares them under `widgets:` in

`umbrel-app.yml` (`id`, `type`, `refresh`, `endpoint: "<service>:<port>/<path>"`, `example` for the

picker). umbreld resolves `<service>` to the container IP of `<app-id>\_<service>\_1` and fetches the

JSON directly from the host: no app\_proxy, no Umbrel login, the container's internal port.



\- The JSON must carry `refresh` as a string (`"2m"`): umbreld parses it with `ms()` and fails the

&#x20; widget without it, and it, not the manifest's, sets the polling interval. umbrelOS renders the

&#x20; manifest's `type` and uses the response's `link` (a path on the app's own URL).

\- None of this store's apps answer in that format, so this store builds its own, in `packages/`

&#x20; (Bun workspaces, one `Dockerfile` with `PACKAGE` as build arg):

&#x20; - `core/`: shared code, imported as `@mathieu/core/<module>`: HTTP, formatting, env, and the

&#x20;   umbrelOS widget protocol (`widget.ts`: widget types and the handler that serves them).

&#x20; - `widgets/` → `ghcr.io/mathieuletyrant/umbrel-widgets`: the server of the store's app widgets.

&#x20;   An app adds a `widget` service with that image and `WIDGET\_APP=<app>`; each app's widgets are

&#x20;   `src/apps/<app>.ts`, registered in `src/apps/index.ts`.

&#x20; - Tests live next to each package, in `<package>/test/`.

\- A failing app answers with the widget's `fallback` over HTTP 200 (an HTTP error makes umbrelOS

&#x20; show an error), and calls to the app time out after 3 s (umbreld has no timeout).

\- Read keys from `${APP\_PASSWORD}` or a setting the user fills in. Never a key copied by hand into

&#x20; the compose, never another app's files.

\- The `Packages` workflow runs `bun run typecheck` and `bun test` on every push, and publishes each

&#x20; image the first time its version from `packages/<package>/package.json` is pushed, from any

&#x20; branch. Published versions are never overwritten: bump the version to ship a change.

\- Renovate ignores the store's own images (`ghcr.io/mathieuletyrant/\*\*`, except Spotarr and Snug: their own

&#x20; repos release them, so Renovate opens its PRs like any upstream app): the PR that bumps a

&#x20; package's version also pins the new digest (the run summary prints it) in every app using that

&#x20; image, with a `-patch.N` bump. `validate\_apps.py` fails an app whose own-image tag differs from

&#x20; its package's version (each `package.json` names its `image`).

\- Verify with a `widget: <id>` flow step, then a `see` of what the widget renders on the home screen.



\## Verifying an image tag before publishing (avoid "manifest unknown")



Docker image tags often differ from GitHub \*release\* tags (e.g. release

`v1.3.17` but image tag `1.3.17` with no `v`). Always confirm the exact tag and

grab its digest before committing:



```sh

REPO=mescon/healarr        # owner/name on ghcr.io

TAG=1.3.17

token=$(curl -s "https://ghcr.io/token?scope=repository:$REPO:pull" \\

&#x20; | sed -E 's/.\*"token":"(\[^"]+)".\*/\\1/')

\# list tags

curl -s -H "Authorization: Bearer $token" \\

&#x20; "https://ghcr.io/v2/$REPO/tags/list" | tr ',' '\\n'

\# confirm tag + get the digest to pin

curl -sI -H "Authorization: Bearer $token" \\

&#x20; -H "Accept: application/vnd.oci.image.index.v1+json" \\

&#x20; "https://ghcr.io/v2/$REPO/manifests/$TAG" \\

&#x20; | tr -d '\\r' | awk -F': ' 'tolower($1)=="docker-content-digest"{print $2}'

```



A wrong tag surfaces on the Umbrel host as

`Error: (HTTP code 404) unexpected - manifest unknown` during install.



\## Verifying on a test umbrelOS



The `verify-app` skill (`.claude/skills/verify-app/`) runs umbrelOS in Docker, publishes the

working tree as this store, installs an app, runs its first-run setup in Chromium and

writes a proof screenshot:



```sh

node .claude/skills/verify-app/scripts/verify.mjs run mathieu-<name>   # or --changed / --all

```



Each app has a committed flow in `.claude/skills/verify-app/flows/<app-id>.yml` (apps it

needs, log patterns, browser steps). Keep it in sync with the app: a new app gets a flow,

a change that alters the UI or setup updates it. `SKILL.md` documents the format and the

failure triage.



\## Automated updates



Renovate (`renovate.json`) opens one PR per image bump, with the manifest `version:` bumped

alongside. It runs in this repo's `Renovate` workflow, as the `mathieu-release` GitHub App (key in

the `RELEASE\_APP\_PRIVATE\_KEY` secret), not the hosted Mend app: hourly, and at once when a release of

one of the owner's own apps (quai-app's `release` workflow) sends `image-published` after pushing

its images. Run it by hand from Actions → Renovate → Run workflow. Digest-only updates (a rebuild of the same tag:

hotio, nginx, postgres sidecars) only come on the 1st of the month, and Renovate leaves their

branch alone the rest of the month, so the `-patch.N` bump pushed on it isn't wiped by the next

rebuild. Nothing auto-merges: a Claude routine fires

on each `renovate/\*` PR and runs the `verify-app-and-merge` skill (changelog →

`releaseNotes` → `verify-app` with the proof on the PR → fix and re-verify → merge

verified patch/minor bumps, one comment on the rest). Run it by hand with

`/verify-app-and-merge <pr>`. The routine's cloud environment is prepared by

`.claude/skills/verify-app/scripts/setup-cloud.sh` (its setup script) and checked by

`verify.mjs doctor`.



\## Testing changes on Umbrel



The store polls for git updates periodically. To force a refresh immediately,

remove and re-add the community store in umbrelOS, then install the app. Useful

host-side debugging:



\- `journalctl -u umbrel\*` — install/repo-sync errors

\- `docker logs mathieu-<name>\_<service>\_1` — the app container's own logs

\- `app\_proxy` "address cannot be found" == the service container crashed/exited

