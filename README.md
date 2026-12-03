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
relay when it does not, so you can reach remote machines without opening a port per
service.

- App ID: `ert11er-netbird`
- Upstream version: `0.82.1`
- Opens at: `http://umbrel.local:20347`
- RAM: 1 GB minimum, 2 GB recommended

This package runs the all-in-one NetBird server (management, signal, relay, STUN
and the embedded Dex identity provider) together with the web dashboard, behind a
small Caddy front proxy on a single port.

- **Plain HTTP is intentional**: NetBird peers speak gRPC (HTTP/2) to the server,
  and Umbrel's HTTPS ingress only forwards HTTP/1.1. The dashboard and API are
  reachable at `http://umbrel.local:20347`.
- **First-run setup**: The setup page is only available while no user exists, so
  create the admin account right after installing via `http://umbrel.local:20347/setup`.
- **Peer connectivity**: If `.local` names do not resolve on a device, pass the
  Umbrel's IP address to `netbird up --management-url` instead.
- **STUN and relay**: STUN listens on UDP 3478 and the server on TCP 20347. Forward
  both on your router if peers outside your LAN should connect directly or use the
  relay.
- **Data persistence**: Users, peers, keys and settings are stored in the app's data
  directory.

### 9Drive

[9Drive](https://9drive.zenhosta.com/) combines multiple Google Drive accounts and
S3-compatible storage buckets into one self-hosted file manager. Connect your
accounts, see combined quota on a single dashboard, and let uploads automatically
route to the account with enough free space.

- App ID: `ert11er-9drive`
- Upstream version: `main`
- Opens at: `http://umbrel.local:5173`
- RAM: 1 GB minimum, 2 GB recommended

This package runs the 9Drive all-in-one Docker container with MySQL, a Node.js
backend, and a React frontend. The first account created becomes the admin and
can manage Google OAuth credentials, S3 connections, and app updates.

- **First account is always admin**: The first account created on a fresh install
  automatically becomes the admin. Only the admin can manage Google credentials,
  app updates, and backup/restore functions.
- **Google OAuth required for Drive**: Create a Web OAuth client in Google Cloud
  Console, enable the Google Drive API, and configure the redirect URI
  `http://umbrel.local:4000/connected-accounts/google/callback` (or your
  custom domain). Credentials are saved in Settings → Google Credentials.
- **S3-compatible storage**: Connect AWS S3, Cloudflare R2, MinIO, Wasabi, Backblaze
  B2, or any custom S3 endpoint via Settings → Connect S3.
- **Registration control**: Set `ALLOW_REGISTRATION=false` in the app settings to
  block new sign-ups (including Google) once your account exists.
- **Backend internal**: The Node.js backend runs on port 4000 internally and is not
  published to the host. The React frontend reaches it via the Docker network at
  `http://backend:4000`. Only the frontend (port 5173) is exposed.

```text
  - Open 9Drive at http://umbrel.local:5173 and create an account.
  - Go to Settings → Google Credentials to configure your OAuth client.
  - Connect additional accounts via Settings → Connect Drive or Connect S3.
  - Manage upload routing and quota in the Quota Tracker.
- **Backend internal**: The Node.js backend runs on port 4000 internally and is not
  published to the host. The React frontend reaches it via the Docker network at
  `http://backend:4000`. Only the frontend (port 5173) is exposed.

### Arr Dashboard

[Arr Dashboard](https://github.com/Kha-kis/arr-dashboard) is a unified dashboard
for managing multiple Sonarr, Radarr, Prowlarr, Lidarr, and Readarr instances.
Consolidate your media automation management into a single, secure, and powerful
interface.

- App ID: `ert11er-arr-dashboard`
- Upstream version: `latest`
- Opens at: `http://umbrel.local:3000`
- RAM: 2 GB minimum, 4 GB recommended

This package runs the `khak1s/arr-dashboard:latest` Docker image, which
combines API (Fastify) and web (Next.js) into a single container. The first
account created becomes the admin and can manage service connections, app
updates, and backup/restore functions.

- **First account is always admin**: The first account created on a fresh install
  automatically becomes the admin. Only the admin can manage service connections,
  app updates, and backup/restore functions.
- **Service integration**: Add Sonarr, Radarr, Prowlarr, Lidarr, and/or Readarr
  instances in Settings → Services. Optionally connect Plex, Tautulli, Jellyfin,
  Emby, or Seerr for enhanced features.
- **Storage**: By default uses SQLite at `/config/prod.db`. For PostgreSQL, set
  `DATABASE_URL` in the app settings. Always preserve your `/config` volume when
  upgrading or migrating — loss of `secrets.json` means encrypted API keys cannot
  be decrypted.
- **Incognito mode**: Hide sensitive data (media titles, usernames, server names,
  URLs) across the entire UI — everything disguises as Linux ISO downloads for
  safe screenshotting.
- **Registration control**: Set `ALLOW_REGISTRATION=false` in the app settings to
  block new sign-ups (including Google) once your account exists.

```text
  - Open Arr Dashboard at http://umbrel.local:3000 and create an admin account.
  - Add your *arr service instances in Settings → Services.
  - Optionally connect Plex, Tautulli, Jellyfin, Emby, or Seerr.
  - Use the dashboard for library management, statistics, calendar, and discovery.
---

```text
umbrel-app-store.yml        # store metadata
ert11er-omniroute/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment
  data/                     # committed bind-mount scaffolding
ert11er-netbird/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment
  Caddyfile               # reverse proxy config
  config.yaml.template    # NetBird config template
  exports.sh              # key derivation + relay secret
  data/                     # committed bind-mount scaffolding
ert11er-9drive/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment (Docker build, MySQL + backend + frontend)
  data/                     # committed bind-mount scaffolding
ert11er-arr-dashboard/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment (Docker run with config volume)
  data/                     # committed bind-mount scaffolding
```

```text
umbrel-app-store.yml        # store metadata
ert11er-omniroute/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment
  data/                     # committed bind-mount scaffolding
ert11er-netbird/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment
  Caddyfile               # reverse proxy config
  config.yaml.template    # NetBird config template
  exports.sh              # key derivation + relay secret
  data/                     # committed bind-mount scaffolding
ert11er-9drive/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment (Docker build, MySQL + backend + frontend)
  data/                     # committed bind-mount scaffolding
ert11er-youtarr/
  umbrel-app.yml            # app manifest
  docker-compose.yml        # app deployment (Docker Compose with MariaDB + youtarr)
  data/                     # committed bind-mount scaffolding
```
