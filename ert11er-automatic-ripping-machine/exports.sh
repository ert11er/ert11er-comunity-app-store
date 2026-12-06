#!/bin/sh
# exports.sh - Derives environment variables from APP_SEED for Umbrel install
# This script is sourced by the Umbrel install framework

# Derive a secure config password from the app seed
# This is used for admin authentication and config encryption
if [ -n "$APP_SEED" ]; then
    CONFIG_PASSWORD=$(echo -n "$APP_SEED" | sha256sum | cut -c1-16)
    export CONFIG_PASSWORD
else
    # Fallback: generate a random password
    CONFIG_PASSWORD=$(head -c 16 /dev/null | tr -dc 'a-zA-Z0-9')
    export CONFIG_PASSWORD
fi

# Set default OCTOPATH if not already set
if [ -z "$OCTOPATH" ]; then
    OCTOPATH="/home/arm/config"
fi

# Export for docker compose
export CONFIG_PASSWORD