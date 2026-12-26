# ARM needs no derived variables; its compose reads only ARM_UID/ARM_GID/TZ.
# This file exists to overwrite stale copies of an early exports.sh that
# referenced $APP_SEED under `set -u` and aborted every install.
