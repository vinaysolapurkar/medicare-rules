#!/bin/bash
# Fetch current CFR Title 42 sections relevant to Medicare.
# Downloads Part listings from eCFR API and generates section index.

set -e

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
OUTPUT_DIR="$BASE_DIR/current"

mkdir -p "$OUTPUT_DIR"

MEDICARE_PARTS=("422" "423" "424" "417" "405" "409" "410" "411" "460" "400")

echo "Fetching CFR Title 42 parts..."
echo "Output: $OUTPUT_DIR"

fetch_part() {
  local part=$1
  local outfile="$OUTPUT_DIR/part-${part}.json"
  
  # eCFR API v2 - structured section list
  local url="https://www.ecfr.gov/api/rader/v2/section-list/42/1/${part}.json"
  
  echo "  Part $part..."
  if curl -s --max-time 20 -L "$url" -o "$outfile" 2>/dev/null; then
    echo "    Saved: $outfile"
  else
    echo "    Failed: $url"
    rm -f "$outfile"
  fi
}

for part in "${MEDICARE_PARTS[@]}"; do
  fetch_part "$part"
done

echo ""
echo "Generating index..."
cat > "$OUTPUT_DIR/INDEX.md" << 'EOF'
# CFR Title 42 — Current Medicare Parts Index

## Parts Fetched

EOF

for part in "${MEDICARE_PARTS[@]}"; do
  if [ -f "$OUTPUT_DIR/part-${part}.json" ]; then
    echo "- Part $part: part-${part}.json" >> "$OUTPUT_DIR/INDEX.md"
  fi
done

echo ""
echo "Done."