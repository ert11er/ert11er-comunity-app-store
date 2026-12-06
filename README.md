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

### 9Drive

[9Drive](https://9drive.zenhosta.com) is a storage gateway web app for connecting
multiple Google Drive accounts and S3 buckets into one virtual storage dashboard.

- App ID: `ert11er-9drive`
- Upstream version: `latest`
- Opens at: `http://umbrel.local:5173`
- RAM: 2 GB minimum, 4 GB recommended

The package includes MySQL and builds the frontend and backend from upstream.
Frontend runs on port 5173, backend on port 4000 (internal only by default).
Connect Google Drive accounts via OAuth or configure S3-compatible storage.
The first account becomes the admin and can manage connections, updates, and
backup/restore functions.

### Arr Dashboard

[Arr Dashboard](https://github.com/Kha-kis/arr-dashboard) is a unified dashboard
for managing Sonarr, Radarr, Prowlarr, Lidarr, Readarr, Plex, Tautulli,
Jellyfin, Emby, and Seerr instances.

- App ID: `ert11er-arr-dashboard`
- Upstream version: `latest`
- Opens at: `http://umbrel.local:3000`
- RAM: 2 GB minimum, 4 GB recommended

The package runs `khak1s/arr-dashboard:latest` with a Fastify API and Next.js
web frontend. Defaults to SQLite storage at `/config/prod.db`. udev rules are
needed for optical drive detection in headless/server environments. The first
account created becomes the admin and can manage service connections, updates,
and backup/restore functions.

### Youtarr

[Youtarr](https://github.com/DialmasterOrg/Youtarr) is a self-hosted YouTube
downloader powered by yt-dlp that automatically downloads, organizes, and
schedules channel content with Plex, Jellyfin, and Emby integration.

- App ID: `ert11er-youtarr`
- Upstream version: `latest`
- Opens at: `http://umbrel.local:3087`
- RAM: 2 GB minimum, 4 GB recommended

The package runs `dialmaster/youtarr:latest` with Docker Compose including
optional MariaDB. Defaults to SQLite storage at `/app/config`. YouTube
authentication can be set up via cookies file or OAuth. The first account
created becomes the admin and can manage service connections, updates, and
backup/restore functions.

### Automatic Ripping Machine (ARM)

[Automatic Ripping Machine (ARM)](https://b3n.org/automatic-ripping-machine)
fully automates Blu-ray, DVD and audio disc ripping. Insert a disc, and ARM
detects its type, rips it using MakeMKV or HandBrake, transcodes if needed, and
sends notifications.

- App ID: `ert11er-automatic-ripping-machine`
- Upstream version: `latest`
- Opens at: `http://umbrel.local:8080`
- RAM: 2 GB minimum, 4 GB recommended

The package runs `automaticrippingmachine/automatic-ripping-machine:latest`
Docker container with a Python Flask UI for job management and disc ripping
configuration. Requires one or more optical drives (Blu-ray, DVD, CD) to
function. The first account created becomes the admin and can configure drive
settings, ripper preferences, and notification channels.

---

```text
  ert11er-omniroute/          # AI gateway (port 20128)
  ert11er-netbird/            # WireGuard mesh (port 20347)
  ert11er-9drive/             # Storage gateway (port 5173)
  ert11er-arr-dashboard/      # Unified *arr dashboard (port 3000)
  ert11er-youtarr/            # YouTube downloader (port 3087)
  ert11er-automatic-ripping-machine/  # Disc ripping (port 8080)
umbrel-app-store.yml        # store metadata
```