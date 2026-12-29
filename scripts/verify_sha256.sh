#!/usr/bin/env bash
# Compare a downloaded cytv file with the SHA256SUMS list from the same release.
# Download both files from the official GitHub release page. Do not reuse an
# old checksum after you download a newer installer.

set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/verify_sha256.sh <downloaded-file> [SHA256SUMS]

If SHA256SUMS is omitted, the script looks for ./SHA256SUMS.

Example:
  scripts/verify_sha256.sh ./downloads/cytv-linux-x64 ./downloads/SHA256SUMS
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if [[ $# -lt 1 || $# -gt 2 ]]; then
  usage >&2
  exit 1
fi

FILE="$1"
SUMS="${2:-SHA256SUMS}"

if [[ ! -f "$FILE" ]]; then
  echo "error: file not found: $FILE" >&2
  exit 1
fi

if [[ ! -f "$SUMS" ]]; then
  echo "error: checksum list not found: $SUMS" >&2
  echo "Download SHA256SUMS from the same GitHub release as the installer." >&2
  exit 1
fi

BASENAME="$(basename "$FILE")"

if command -v sha256sum >/dev/null 2>&1; then
  HASH_CMD=(sha256sum)
elif command -v shasum >/dev/null 2>&1; then
  HASH_CMD=(shasum -a 256)
else
  echo "error: sha256sum or shasum is required" >&2
  exit 1
fi

ACTUAL="$("${HASH_CMD[@]}" "$FILE" | awk '{print $1}')"
EXPECTED="$(awk -v name="$BASENAME" '$2 == name { print $1; found=1 } END { if (!found) exit 1 }' "$SUMS" || true)"

if [[ -z "$EXPECTED" ]]; then
  echo "error: $BASENAME is not listed in $SUMS" >&2
  exit 1
fi

if [[ "$ACTUAL" != "$EXPECTED" ]]; then
  echo "error: SHA256 mismatch for $BASENAME" >&2
  echo "expected: $EXPECTED" >&2
  echo "actual:   $ACTUAL" >&2
  exit 1
fi

echo "SHA256 matches for $BASENAME"
