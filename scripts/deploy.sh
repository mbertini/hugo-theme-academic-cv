#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="${DEPLOY_CONFIG:-$ROOT/scripts/deploy.conf}"
PUBLISH=0
DELETE=0

for arg in "$@"; do
  case "$arg" in
    --publish) PUBLISH=1 ;;
    --delete) DELETE=1 ;;
    --dry-run) PUBLISH=0 ;;
    *) printf 'Unknown option: %s\nUsage: %s [--dry-run|--publish] [--delete]\n' "$arg" "$0" >&2; exit 2 ;;
  esac
done

if [[ ! -f "$CONFIG" ]]; then
  printf 'Deployment is not configured. Copy scripts/deploy.conf.example to scripts/deploy.conf and set DEPLOY_TARGET.\n' >&2
  exit 2
fi
# This file is a local shell config and must only be sourced if you trust its contents.
# shellcheck source=/dev/null
source "$CONFIG"

if [[ -z "${DEPLOY_TARGET:-}" ]]; then
  printf 'DEPLOY_TARGET must be set in %s.\n' "$CONFIG" >&2
  exit 2
fi
if [[ ! -f "$ROOT/public/index.html" ]]; then
  printf 'Build the site first; public/index.html is missing.\n' >&2
  exit 2
fi
if ! command -v rsync >/dev/null 2>&1; then
  printf 'rsync is required for deployment.\n' >&2
  exit 1
fi

args=(-avz)
if (( PUBLISH == 0 )); then
  args+=(--dry-run)
fi
if (( DELETE == 1 )); then
  args+=(--delete)
fi
rsync "${args[@]}" "$ROOT/public/" "$DEPLOY_TARGET"