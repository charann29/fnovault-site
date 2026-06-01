#!/bin/bash
# auto-sync-loop.sh
# Watches pipeline output, syncs into Astro site, rebuilds on change.
# Runs forever until killed. Sleep-safe via caffeinate.

set -u
cd "$(dirname "$0")/.."
SITE_ROOT="$(pwd)"
LOG="$SITE_ROOT/logs/auto-sync.log"
mkdir -p "$SITE_ROOT/logs"

echo "[$(date '+%F %T')] auto-sync-loop starting | site=$SITE_ROOT" >> "$LOG"

INTERVAL_SECS=60
LAST_BUILD_HASH=""

while true; do
  TS=$(date '+%F %T')

  # 1. Sync pipeline → content collection
  SYNC_OUT=$(node scripts/sync-pipeline-output.mjs 2>&1)
  echo "[$TS] $SYNC_OUT" >> "$LOG"

  # 1b. Apply publishing-quality gates before any promotion/indexing
  QUALITY_OUT=$(node scripts/quality-gate-articles.mjs 2>&1)
  echo "[$TS] $QUALITY_OUT" >> "$LOG"

  # 1c. Add answer-engine metadata and llms.txt (GEO)
  GEO_OUT=$(node scripts/enrich-geo.mjs 2>&1)
  echo "[$TS] $GEO_OUT" >> "$LOG"

  # 1d. Inject internal links between articles (SEO)
  LINK_OUT=$(node scripts/inject-internal-links.mjs 2>&1)
  echo "[$TS] $LINK_OUT" >> "$LOG"

  # 2. Hash the content collection — only rebuild if something changed
  CURRENT_HASH=$((find src/content -type f \( -name "*.md" -o -name "*.json" \) -exec stat -f "%m %N" {} \; 2>/dev/null; find public -maxdepth 1 -name "llms.txt" -exec stat -f "%m %N" {} \; 2>/dev/null) | sort | md5)

  if [ "$CURRENT_HASH" != "$LAST_BUILD_HASH" ] && [ -n "$CURRENT_HASH" ]; then
    echo "[$TS] content changed — rebuilding site" >> "$LOG"
    BUILD_OUT=$(npx --no astro build 2>&1 | tail -20)
    BUILD_STATUS=$?
    if [ $BUILD_STATUS -eq 0 ]; then
      PAGE_COUNT=$(find dist -name "*.html" | wc -l | tr -d ' ')
      echo "[$TS] build ✓ | pages=$PAGE_COUNT" >> "$LOG"
      LAST_BUILD_HASH="$CURRENT_HASH"
    else
      echo "[$TS] build ✗ — see error below" >> "$LOG"
      echo "$BUILD_OUT" >> "$LOG"
    fi
  fi

  sleep $INTERVAL_SECS
done
