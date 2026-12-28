# ert11er Community App Store

A small Umbrel Community App Store. Add this repository's URL in the umbrelOS
App Store settings to install the apps below.

## Apps

### OmniRoute

[OmniRoute](https://www.omniroute.online/) is a self-hosted AI gateway that puts
380+ cloud and local providers behind one OpenAI-compatible endpoint, with
automatic fallback, routing strategies, quota tracking, and usage analytics.

- App ID: `ert11er-omniroute`
- Upstream version: `3.8.53`
- Opens at: `http://umbrel.local:20128`
- RAM: 2 GB minimum, 4 GB recommended, 8 GB+ for heavy coding agents

The package runs the pinned `diegosouzapw/omniroute:3.8.53-web` image plus the
upstream `redis:8.6.5-alpine` sidecar. The dashboard password is generated per
install and shown in Umbrel, and the `/v1` API requires an API key created in
the dashboard.

### NetBird

[NetBird](https://netbird.io/) builds a private WireGuard mesh between your devices
and servers. Peers connect directly when the network allows it and fall back to a
relay when it does not, so you can securely connect to your home network from
anywhere in the world.

- App ID: `ert11er-netbird`
- Upstream version: `0.82.1`
- Opens at: `http://umbrel.local:20347`
- RAM: 1 GB minimum, 2 GB recommended

The package runs the `netbirdio/netbird-server` container with management,
signal, relay, and STUN servers, plus embedded Dex for authentication. The
dashboard is accessible via HTTP, while gRPC traffic uses Caddy's h2c passthrough.
Plain HTTP origins are used for `exposedAddress`, `issuer`, and dashboard env.
Note: HTTPS ingress is not directly supported due to gRPC-over-h2c constraints.

### Arr Dashboard

[Arr Dashboard](https://github.com/Kha-kis/arr-dashboard) is a unified dashboard
for managing Sonarr, Radarr, Prowlarr, Lidarr, Readarr, Plex, Tautulli,
Jellyfin, Emby, and Seerr instances.

- App ID: `ert11er-arr-dashboard`
- Upstream version: `2.25.3`
- Opens at: `http://umbrel.local:3000`
- RAM: 2 GB minimum, 4 GB recommended

The package runs the pinned `khak1s/arr-dashboard:2.25.3` image with a Fastify
API and Next.js web frontend. Defaults to SQLite storage at `/config/prod.db`.
The first account created becomes the admin and can manage service connections,
updates, and backup/restore functions.

### Youtarr

[Youtarr](https://github.com/DialmasterOrg/Youtarr) is a self-hosted YouTube
downloader powered by yt-dlp that automatically downloads, organizes, and
schedules channel content with Plex, Jellyfin, and Emby integration.

- App ID: `ert11er-youtarr`
- Upstream version: `1.97.2`
- Opens at: `http://umbrel.local:3087`
- RAM: 2 GB minimum, 4 GB recommended

The package runs the pinned `dialmaster/youtarr:v1.97.2` image plus the bundled
MariaDB 10.3 database. Database, config, jobs, images and downloaded videos are
stored under the app's `data` folder. YouTube authentication can be set up via
cookies file or OAuth. The first account created becomes the admin and can
manage service connections, updates, and backup/restore functions.

### Automatic Ripping Machine (ARM)

[Automatic Ripping Machine (ARM)](https://b3n.org/automatic-ripping-machine)
fully automates Blu-ray, DVD and audio disc ripping. Insert a disc, and ARM
detects its type, rips it using MakeMKV or HandBrake, transcodes if needed, and
sends notifications.

- App ID: `ert11er-automatic-ripping-machine`
- Upstream version: `2.25.0`
- Opens at: `http://umbrel.local:8080`
- RAM: 2 GB minimum, 4 GB recommended

The package runs the pinned
`automaticrippingmachine/automatic-ripping-machine:2.25.0` container with a
Python Flask UI for job management and disc ripping configuration and passes
through optical drives (`/dev/sr0`–`/dev/sr3`, `/dev/bus/usb`). Requires one or
more optical drives (Blu-ray, DVD, CD) to function. The default admin login is
`admin` / `password`; change it after first sign-in.

### REDCELL

[REDCELL](https://github.com/martian56/redcell) is a self-hosted AI red-team and
penetration testing platform: LLM-driven multi-agent runs with scope guardrails,
Kali tool execution in Docker, a live operator console, playbooks, a
reverse-shell catcher, and reporting.

- App ID: `ert11er-redcell`
- Upstream version: `0.22.2` (Kali `1.3.0`, mobile `1.1.0`)
- Opens at: `http://umbrel.local:20580`
- Architecture: `linux/amd64` only (upstream publishes no arm64 REDCELL images)
- RAM: 4 GB minimum, 8 GB+ recommended for concurrent runs; 15+ GB free disk

Sign in as `admin` with the password shown on the Umbrel app page, then add an
LLM provider API key in Settings. Password changes made inside REDCELL survive
updates; the built-in Docker Compose self-updater is disabled so updates ship
through the store.

The package runs the pinned `redcell-api`, `redcell-worker`, and `redcell-web`
`0.22.2` images behind a Caddy front proxy and `app_proxy`, plus pinned
PostgreSQL/pgvector, password-protected Redis, and SeaweedFS S3 (none of those
ports published to the host). Secrets are derived per install from the Umbrel
seed; default tool images are pinned to `1.3.0`/`1.1.0` instead of `latest`
while still on their defaults.

Intentional deviations from the web-only proxy baseline, all justified by
upstream architecture:

- `/var/run/docker.sock` is mounted into `api` and `worker`: REDCELL's
  `LocalDockerBackend` shells out to `docker` to spawn Kali containers on
  `--network host` on the host daemon. This is inherent to REDCELL (its code
  hardcodes `/var/run/docker.sock`).
- `worker` publishes TCP `4444-4464:4444-4464` for reverse-shell catcher
  listeners that bind inside `worker` (mirrors upstream
  `docker-compose.catch.yml`); `REDCELL_CALLBACK_HOST` is set to the host's
  primary IPv4 address (fallback `DEVICE_DOMAIN_NAME`). Users behind NAT or
  wanting fewer open ports can use REDCELL's ngrok tunnel option instead.

The `skills/verify-app/flows/ert11er-redcell.yml` flow is currently a scaffold
(sign-in screen only) and has not yet been run on a test umbrelOS host.

## Repository checks

This store has its own validator for the packaging rules (see `agents.md`):

```sh
python3 .github/scripts/validate_apps.py
```

It checks app id/folder prefix, manifest fields and categories, port range and
uniqueness, `storage.dataRoot`, `app_proxy` wiring, pinned images (tag + digest,
no `latest`), `restart: on-failure`, no `build:`/`container_name`/named
volumes, and that every `${APP_DATA_DIR}` bind source is committed. CI runs it
on every push and pull request (`.github/workflows/validate-apps.yml`).

## Verifying an app

The `verify-app` skill runs umbrelOS in Docker, installs an app from the
working tree, exercises its first-run flow in Chromium, and writes a proof
screenshot:

```sh
node skills/verify-app/scripts/verify.mjs doctor
node skills/verify-app/scripts/verify.mjs run ert11er-youtarr
```

Each app has a flow in `skills/verify-app/flows/<app-id>.yml`. See
`skills/verify-app/SKILL.md` for the format and flags.

---

```text
  ert11er-omniroute/          # AI gateway (port 20128)
  ert11er-netbird/            # WireGuard mesh (port 20347)
  ert11er-arr-dashboard/      # Unified *arr dashboard (port 3000)
  ert11er-youtarr/            # YouTube downloader (port 3087)
  ert11er-automatic-ripping-machine/  # Disc ripping (port 8080)
  ert11er-redcell/            # AI red-team orchestration (port 20580; TCP 4444-4464 callbacks; amd64 only)
umbrel-app-store.yml        # store metadata
```