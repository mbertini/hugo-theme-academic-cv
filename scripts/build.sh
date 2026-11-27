#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v hugo >/dev/null 2>&1; then
  printf 'Hugo is required. Install the version pinned in hugoblox.yaml (0.170.1).\n' >&2
  exit 1
fi

if [[ ! -d node_modules ]]; then
  if [[ -f pnpm-lock.yaml ]]; then
    if command -v pnpm >/dev/null 2>&1; then
      pnpm install --frozen-lockfile
    else
      npm install --no-package-lock
    fi
  elif [[ -f package-lock.json ]]; then
    npm ci
  else
    npm install --no-package-lock
  fi
fi

HUGO_ENVIRONMENT=production hugo --minify --gc --cleanDestinationDir

if [[ -f package.json ]] && node -e "process.exit(require('./package.json').dependencies?.pagefind ? 0 : 1)"; then
  if command -v pnpm >/dev/null 2>&1 && [[ -f pnpm-lock.yaml ]]; then
    pnpm exec pagefind --site public
  else
    npx --no-install pagefind --site public
  fi
fi

printf 'Static site ready in %s/public\n' "$ROOT"