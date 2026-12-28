# ert11er Community App Store — agent notes

This repository publishes the **ert11er** Umbrel Community App Store. Store id is
`ert11er` (`umbrel-app-store.yml`); every app folder and app id is prefixed
`ert11er-`.

Current apps:

| App | Folder | Category |
| --- | --- | --- |
| OmniRoute | `ert11er-omniroute` | `ai` |
| NetBird | `ert11er-netbird` | `networking` |
| Arr Dashboard | `ert11er-arr-dashboard` | `media` |
| Youtarr | `ert11er-youtarr` | `media` |
| Automatic Ripping Machine (ARM) | `ert11er-automatic-ripping-machine` | `media` |
| REDCELL | `ert11er-redcell` | `ai` |

## Adding or updating an app

1. Create `ert11er-<name>/` containing `umbrel-app.yml`, `docker-compose.yml`,
   and any files the compose mounts (`*.template`, `exports.sh`, config files).
2. Model packaging on the official apps
   (<https://github.com/getumbrel/umbrel-apps>) and on this store's existing
   apps — `ert11er-arr-dashboard` is the reference for a simple proxied web app.
3. **No `build:`.** Umbrel installs prebuilt images only. If upstream publishes
   no official image, the app cannot ship here (do not use a random fork).
4. Pin every image as `repo:tag@sha256:<multi-arch-manifest-list-digest>`
   (see "Pinning images" below). The digest must be the manifest **list** so
   the same package works on linux/amd64 and linux/arm64.
5. Persist data under `${APP_DATA_DIR}/data/...` and commit every bind-mount
   source directory with a `.gitkeep` (see "Data" below).
6. Wire the manifest: lowercase `category`, a real `icon`, the upstream
   `repo`/`support`/`website`, `storage.dataRoot: data`, and accurate notes.
7. Add `skills/verify-app/flows/ert11er-<name>.yml` (scaffold is fine; grow it
   with a real `explore`/`run`).
8. Run the checks: `python3 .github/scripts/validate_apps.py` (this store's
   rules) and, when available, the official Umbrel linter. Only commit/push
   when the user asks.

## docker-compose.yml conventions

Front web apps with `app_proxy` and never publish a raw web port:

```yaml
services:
  app_proxy:
    environment:
      # <app-id>_<docker-service-name>_1
      APP_HOST: ert11er-<name>_<service>_1
      APP_PORT: <internal port>

  <service>:
    image: <repo>:<tag>@sha256:<digest>
    restart: on-failure
    volumes:
      - ${APP_DATA_DIR}/data:/app/data
```

Rules:

- **`app_proxy` is required** for every app with an HTTP UI. Its `APP_HOST`
  must be `<app-id>_<service>_1` for a service defined in the same file.
- **No raw `ports:`** for a web UI. NetBird is the documented exception: it
  publishes its Caddy front (TCP 20347) and STUN (UDP 3478) directly because
  peers need h2c gRPC and UDP, which Umbrel's HTTP/1.1 proxy cannot carry.
- **No `container_name`** — Umbrel injects container names.
- **`restart: on-failure`** for long-running services (not `unless-stopped` /
  `always`). `app_proxy` normally has no `restart` key.
- **No top-level named `volumes:` or named `networks:`.** Umbrel provides the
  network; persist with `${APP_DATA_DIR}` binds.
- **Do not add `cap_drop`, `security_opt: no-new-privileges`, or similar**
  unless the image is proven to tolerate them. Many entrypoints use
  `gosu`/`su-exec` + `chown` and need `CAP_SETUID`/`CAP_SETGID`/`CAP_CHOWN`.
  Dropping caps makes them exit, and `app_proxy` then logs
  `The address '<id>_<svc>_1' cannot be found`.
- **UID/GID:** Umbrel owns app data as **1000:1000**. For linuxserver-style
  images set `PUID`/`PGID` to `1000`; for images with their own variables use
  those (ARM uses `ARM_UID`/`ARM_GID`). Youtarr runs as `1000:1000`.
- **`TZ`** defaults to `Etc/UTC` (`${TZ:-UTC}`); never a personal timezone.
- **Data** lives under `${APP_DATA_DIR}/data/...`. Keep the literal
  `${UMBREL_ROOT}/data/storage/downloads:/downloads` mount for media apps —
  umbrelOS rewrites it to `home/Downloads` at install; hardcoding
  `home/Downloads` breaks older umbrelOS.
- **Headless apps** (no web UI) still need a proxy target. Add a tiny status
  web sidecar (e.g. `nginx:alpine` serving a static page) as the `app_proxy`
  target and run the worker separately. Expose per-user settings through
  `environment:` in `umbrel-app.yml`.
- **Do not auto-wire apps.** Never read another app's API key/files or run
  scripts that call APIs to connect apps. The user connects them in each
  app's UI; document the address (`http://<other-app-id>_<service>_1:<port>`).

## umbrel-app.yml conventions

- `id` must equal the folder name and start with `ert11er-`.
- `manifestVersion: 1`.
- Lowercase `category`, one of: `ai`, `bitcoin`, `files`, `finance`, `gaming`,
  `media`, `networking`, `productivity`, `social`, `utilities`.
- `port` is the **host** port Umbrel binds; keep it unique across the store and
  never use 80/443. It is independent of the container's internal `APP_PORT`.
- `storage:\n  dataRoot: data` (opt-in to movable app data and automatic
  `${APP_DATA_DIR}/data/...` creation). Still ship `.gitkeep` files so the
  folders exist and are owned by 1000 at install.
- `icon` must be a real URL; `gallery` a list (prefer images committed in-repo,
  1440×900 JPG). `gallery: []` only when there is no UI worth showing.
- Add `backupIgnore:` for regenerable data (caches, Redis, Caddy state).
- `version` must match the shipped image tag (e.g. `2.25.3`, `1.97.2`).
- `defaultUsername`/`defaultPassword` only when the app really has fixed
  defaults; otherwise leave empty.
- `developers`/`submitter`/`submission`/`repo`/`support` must be accurate.
- Release notes: short, user-facing, no marketing.

## Pinning images

Always confirm the exact tag and manifest-list digest before committing:

```sh
REPO=owner/image
TAG=1.2.3
# tag metadata (digest is the manifest list)
curl -s "https://hub.docker.com/v2/repositories/$REPO/tags/$TAG" \
  | jq -r '.digest'
```

Pin as `repo:$TAG@sha256:<digest>`. A wrong tag fails install with
`manifest unknown`. Avoid `latest`; if a project only ships `latest`, pin
`latest@sha256:...` and bump the digest deliberately.

## Checks

### This store's validator

```sh
python3 .github/scripts/validate_apps.py
```

It checks, per app: id/folder/prefix, required manifest keys, lowercase
category, port range/uniqueness, `storage.dataRoot`, `app_proxy` and its
`APP_HOST`, no `build:`, pinned images (tag + digest, no `latest`), `restart:
on-failure`, no `container_name`, no named volumes, and that every
`${APP_DATA_DIR}` bind source is committed (`.gitkeep` or a shipped file).
Exit code 1 on errors; warnings do not fail. CI runs it on push/PR
(`.github/workflows/validate-apps.yml`).

### Official Umbrel linter

The official linter is the authority for Umbrel acceptance. When it is
available:

```sh
node .tools/lint-apps.mjs --all --check-images --root <root>
```

ARM is expected to raise two intentional warnings (`access.devices` and
`access.host_mount`) because it passes through optical drives.

## Verifying on a test umbrelOS

The `verify-app` skill (`skills/verify-app/`) runs umbrelOS in Docker, publishes
the working tree as this store, installs an app, runs its flow in Chromium, and
writes a proof screenshot.

```sh
V=skills/verify-app/scripts/verify.mjs
node $V doctor                               # can this machine verify?
node $V run ert11er-youtarr                  # one app
node $V run --changed                        # apps touched vs origin/master
node $V run --all                            # the whole store
```

Each app has a flow in `skills/verify-app/flows/<app-id>.yml`. See
`skills/verify-app/SKILL.md` for the format, flags, and failure triage. A new
or changed app gets a flow update in the same change. A flow that has never
been run is a **scaffold**, not proof — run it and read the proof image before
calling the app verified.

## Updates (Renovate / Dependabot)

- `renovate.json` and `.github/dependabot.yml` handle image bumps.
- Optional per-app wiring: a `# renovate: datasource=docker depName=<image>`
  line right above `version:` in `umbrel-app.yml`, plus a
  `{ "matchPackageNames": ["<image>"], "commitMessageTopic": "<Name>" }` rule
  in `renovate.json` (alphabetical by topic). If you add the annotation, add
  the matching rule; the validator reports an annotation without a rule.
- Any image change must bump the app `version` so existing installs restart.
  For packaging-only changes use a `-patch.N` suffix (e.g. `1.2.3-patch.1`).
- Do not close a Renovate PR; let the next run or a human resolve it.

## Troubleshooting on a real Umbrel

- `journalctl -u umbrel*` — install/repo-sync errors.
- `docker logs ert11er-<name>_<service>_1` — the app container's logs.
- `app_proxy` "address cannot be found" — the target service crashed/exited.
- Store changes are picked up on the update poll; to force it, remove and
  re-add the community store in umbrelOS, then install the app.
