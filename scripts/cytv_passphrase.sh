#!/usr/bin/env bash
# Run cytv and supply the Developer Mode passphrase from a hidden prompt.
# The passphrase is never written to disk and never placed on the command line.
#
# This wrapper was not re-run against a TV while this repository was published.
# If cytv uses a prompt this script does not recognise, run cytv interactively.

set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/cytv_passphrase.sh --host <TV-IP> [--cytv PATH] -- <cytv arguments>

Examples:
  scripts/cytv_passphrase.sh --host <TV-IP> -- install --edition no-root
  scripts/cytv_passphrase.sh --host <TV-IP> -- status --edition no-root
  scripts/cytv_passphrase.sh --host <TV-IP> -- restore --edition no-root

The wrapper always adds --host <TV-IP> unless you already passed --host.
It prompts for the six-character Developer Mode passphrase with hidden input.
EOF
}

CYTV_BIN="${CYTV_BIN:-}"
HOST=""
PASSTHRU=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --host)
      if [[ $# -lt 2 ]]; then
        echo "error: --host needs a value" >&2
        exit 1
      fi
      HOST="$2"
      shift 2
      ;;
    --cytv)
      if [[ $# -lt 2 ]]; then
        echo "error: --cytv needs a path" >&2
        exit 1
      fi
      CYTV_BIN="$2"
      shift 2
      ;;
    --)
      shift
      PASSTHRU+=("$@")
      break
      ;;
    *)
      PASSTHRU+=("$1")
      shift
      ;;
  esac
done

if [[ -z "$HOST" ]]; then
  read -r -p "TV address (<TV-IP>): " HOST
fi

if [[ -z "$HOST" ]]; then
  echo "error: a TV address is required" >&2
  exit 1
fi

if [[ -z "$CYTV_BIN" ]]; then
  if [[ -x "./cytv" ]]; then
    CYTV_BIN="./cytv"
  elif command -v cytv >/dev/null 2>&1; then
    CYTV_BIN="$(command -v cytv)"
  else
    echo "error: cytv not found. Pass --cytv PATH or put ./cytv in the current directory." >&2
    exit 1
  fi
fi

if ! command -v expect >/dev/null 2>&1; then
  echo "error: expect is required for this wrapper. Install expect, or run cytv yourself and type the passphrase when asked." >&2
  exit 1
fi

if [[ ${#PASSTHRU[@]} -eq 0 ]]; then
  PASSTHRU=(install --edition no-root)
fi

HAS_HOST=0
for arg in "${PASSTHRU[@]}"; do
  if [[ "$arg" == "--host" ]]; then
    HAS_HOST=1
    break
  fi
done

CMD=("$CYTV_BIN")
if [[ "$HAS_HOST" -eq 0 ]]; then
  CMD+=(--host "$HOST")
fi
CMD+=("${PASSTHRU[@]}")

echo "cytv will ask for the Developer Mode passphrase shown on the TV."
echo "Use the TV code, not an LG account password."
read -r -s -p "Passphrase: " CYTV_PASSPHRASE
echo
if [[ -z "$CYTV_PASSPHRASE" ]]; then
  echo "error: passphrase is empty" >&2
  exit 1
fi

export CYTV_PASSPHRASE
trap 'unset CYTV_PASSPHRASE' EXIT

# Remaining arguments after the script are the cytv command.
# The passphrase stays in the environment, not in argv.
expect -f - "${CMD[@]}" <<'EXPECT'
set timeout 180
set passphrase $env(CYTV_PASSPHRASE)
eval spawn -noecho $argv
expect {
  -re -nocase {passphrase} {
    send -- "$passphrase\r"
    interact
  }
  timeout {
    interact
  }
  eof
}
EXPECT
