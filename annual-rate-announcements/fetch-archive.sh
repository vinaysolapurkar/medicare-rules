#!/bin/bash
# Fetch Medicare Rate Announcements from Wayback Machine
# For each year 2015-2026, finds nearest archived snapshot and saves to year folders.

set -e

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA_DIR="$BASE_DIR/data"
ARCHIVE_DIR="$BASE_DIR/archive"

mkdir -p "$ARCHIVE_DIR"

fetch_from_wayback() {
  local url="$1"
  local year="$2"
  local outfile="$ARCHIVE_DIR/${year}-announcement.html"

  echo "Fetching $year from Wayback..."
  
  # Get the CDX API response to find available captures
  local cdx_response
  cdx_response=$(curl -s --max-time 15 "https://web.archive.org/cdx/search/cdx?url=${url}&output=json&limit=5&from=${year}0101&to=${year}1231" 2>/dev/null || echo "[]")
  
  if [ "$cdx_response" = "[]" ] || [ -z "$cdx_response" ]; then
    echo "  No archived snapshot found for $year"
    return 1
  fi
  
  # Parse JSON to get timestamp of closest match
  local timestamp
  timestamp=$(echo "$cdx_response" | python3 -c "
import sys, json
data = json.load(sys.stdin)
if len(data) > 1:
    # Pick the snapshot closest to March of that year (after announcement)
    for row in data[1:]:
        ts = row[1]
        if ts >= '${year}0301' and ts <= '${year}0630':
            print(ts)
            break
    else:
        # Fall back to first available
        print(data[1][1])
" 2>/dev/null || echo "")
  
  if [ -z "$timestamp" ]; then
    echo "  Could not parse timestamp"
    return 1
  fi
  
  # Construct Wayback direct URL
  local archive_url="https://web.archive.org/web/${timestamp}/${url}"
  echo "  Found: $archive_url"
  
  # Fetch and save
  curl -s --max-time 30 -L "$archive_url" -o "$outfile" 2>/dev/null && echo "  Saved: $outfile" || echo "  Failed to fetch"
}

# Read the data.csv and fetch each year
while IFS=, read -r year announcement_type cms_url archive_status notes; do
  # Skip header
  if [ "$year" = "year" ]; then continue; fi
  # Skip if already fetched
  if [ "$archive_status" = "FETCHED" ]; then continue; fi
  
  fetch_from_wayback "$cms_url" "$year"
  
done < "$DATA_DIR/data.csv"

echo ""
echo "Done. Check $ARCHIVE_DIR for downloaded files."