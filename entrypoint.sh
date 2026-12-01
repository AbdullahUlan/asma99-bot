#!/bin/sh
set -eu
: "${DATABASE_URL:?DATABASE_URL required}"
export TELEGRAM_API_TOKEN="${TELEGRAM_API_TOKEN:-${BOT_TOKEN:-}}"
: "${TELEGRAM_API_TOKEN:?BOT_TOKEN or TELEGRAM_API_TOKEN required}"
export APP_ENV=production
goose -dir ./migrations postgres "$DATABASE_URL" up
exec ./husna-bot
