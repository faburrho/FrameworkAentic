#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
export PYTHONPATH=services/platform-api/src
export MYPYPATH=services/platform-api/src:services/workers/src
export PYTHONDONTWRITEBYTECODE=1
results=.ci-results
mkdir -p "$results"

status=0
run_check() {
  local name=$1
  shift
  printf '\n== %s ==\n' "$name"
  if "$@" 2>&1 | tee "$results/$name.log"; then
    return 0
  fi
  printf '%s falló\n' "$name" >&2
  status=1
}

scan_secrets() {
  local release=8.24.2
  local platform checksum asset download_dir
  case "$(uname -m)" in
    x86_64) platform=x64; checksum=fa0500f6b7e41d28791ebc680f5dd9899cd42b58629218a5f041efa899151a8e ;;
    aarch64|arm64) platform=arm64; checksum=574a6d52573c61173add7ddb5e3cc68c0e82cb0735818a1eeb9a0a2de1643fbc ;;
    *) printf 'Arquitectura sin binario de Gitleaks\n' >&2; return 1 ;;
  esac
  asset="gitleaks_${release}_linux_${platform}.tar.gz"
  download_dir=$(mktemp -d) || return
  (
    cd "$download_dir" || exit
    local base="https://github.com/gitleaks/gitleaks/releases/download/v$release"
    curl --fail --silent --show-error --location --retry 3 --remote-name "$base/$asset" &&
      printf '%s  %s\n' "$checksum" "$asset" | sha256sum --check &&
      tar -xzf "$asset" gitleaks
  ) && "$download_dir/gitleaks" version &&
    "$download_dir/gitleaks" git --config .gitleaks.toml --redact=100 --no-banner --log-opts="HEAD" .
  local code=$?
  rm -rf -- "$download_dir"
  return "$code"
}

{
  git rev-parse HEAD
  python --version
  node --version
  npm --version
} > "$results/versions.txt"

run_check python-dependencies python -m pip install -r services/platform-api/requirements.lock \
  -r packages/contracts/requirements.txt -r scripts/ci/requirements.txt
run_check python-versions python -m pip freeze
run_check frontend-install npm --prefix apps/control-tower ci --no-audit
run_check lint python -m ruff check --no-cache services scripts
run_check python-types python -m mypy --explicit-package-bases --cache-dir=/dev/null \
  services/platform-api/src services/workers/src
run_check typescript apps/control-tower/node_modules/.bin/tsc --project apps/control-tower/tsconfig.json --noEmit --incremental false
run_check domain-tests python -m unittest discover -v -s services/platform-api/tests
run_check contracts python scripts/contracts.py --check
run_check secrets scan_secrets
run_check python-audit python -m pip_audit --strict -r services/platform-api/requirements.lock \
  -r packages/contracts/requirements.txt -r scripts/ci/requirements.txt
run_check npm-root-audit npm audit --audit-level=high --json
run_check npm-frontend-audit npm --prefix apps/control-tower audit --audit-level=high --json

exit "$status"
