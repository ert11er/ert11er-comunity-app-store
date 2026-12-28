# REDCELL per-install secrets derived deterministically from the Umbrel seed.
# Sourced by Umbrel's app-script: no shebang, no `set -`, no `cd`, no `exit`,
# and nothing printed to stdout.

# Postgres password (64 hex chars).
export POSTGRES_PASSWORD="$(derive_entropy "app-ert11er-redcell-postgres-password")"

# REDCELL_SECRET_KEY must decode to 32 raw bytes for Fernet (urlsafe base64).
_ert11er_redcell_fernet="$(derive_entropy "app-ert11er-redcell-fernet-key" | openssl dgst -sha256 -binary | openssl base64 -A | tr '+/' '-_')"
export REDCELL_SECRET_KEY="${_ert11er_redcell_fernet}"
unset _ert11er_redcell_fernet

# JWT signing secret (64 hex chars).
export REDCELL_JWT_SECRET="$(derive_entropy "app-ert11er-redcell-jwt-secret")"

# SeaweedFS S3 credentials (alphanumeric, non-default; rendered into s3.json).
export REDCELL_S3_ACCESS_KEY="redcell$(derive_entropy "app-ert11er-redcell-s3-access-key" | cut -c1-16)"
export REDCELL_S3_SECRET_KEY="$(derive_entropy "app-ert11er-redcell-s3-secret-key")"

# Address given to reverse-shell payloads. Listeners run inside the worker
# container (ports 4444-4464 published on the host), so use the Umbrel host's
# primary IPv4 address rather than a Docker-internal gateway address.
_ert11er_redcell_cb_host="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for (i = 1; i < NF; i++) if ($i == "src") {print $(i+1); break}}')"
if [ -z "${_ert11er_redcell_cb_host}" ]; then
  _ert11er_redcell_cb_host="${DEVICE_DOMAIN_NAME:-umbrel.local}"
fi
export REDCELL_CALLBACK_HOST="${_ert11er_redcell_cb_host}"
unset _ert11er_redcell_cb_host
