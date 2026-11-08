#!/bin/sh
set -e

# Railway dynamically injects $PORT; default to 80 if not set
export PORT="${PORT:-80}"

# Default internal backend service URL
export BACKEND_INTERNAL_URL="${BACKEND_INTERNAL_URL:-http://insight-ai.railway.internal:8000}"

# Substitute only PORT and BACKEND_INTERNAL_URL so Nginx internal variables ($host, $uri, etc.) are preserved
envsubst '$PORT $BACKEND_INTERNAL_URL' < /etc/nginx/templates/default.conf.template > /etc/nginx/conf.d/default.conf

echo "Starting Nginx on port ${PORT}, proxying /api/ to ${BACKEND_INTERNAL_URL}/api/..."
exec nginx -g "daemon off;"
