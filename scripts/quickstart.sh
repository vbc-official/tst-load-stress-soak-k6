#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="108"
SKILL_SLUG="tst-load-stress-soak-k6"
REPO_URL="https://github.com/vbc-official/tst-load-stress-soak-k6.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Target Environment" "Dedicated staging base URL, auth tokens/pool, and confirmation it is safe to load."
  printf '  - %s: %s\n' "SLOs and Thresholds" "Target RPS, p95/p99 latency limits (ms), and maximum allowed error rate (%)."
  printf '  - %s: %s\n' "Traffic Profile" "Test type (smoke, load, stress, spike, or soak), stages, and endpoint distribution."
  printf '  - %s: %s\n' "Test Data" "CSV/JSON pool of valid user IDs, SKUs, or queries to avoid unrealistically hitting a single cached row."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Versioned k6 script with `thresholds`, `check()` assertions, and `SharedArray` test data."
  printf '%s\n' "2. [ ] Clean 1-VU smoke run before full load execution."
  printf '%s\n' "3. [ ] Summary report with p50/p95/p99 latency, RPS, error rate, and server resource observations."
  printf '%s\n' "4. [ ] Identified bottleneck and concrete tuning or scaling recommendation."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
