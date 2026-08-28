#!/data/data/com.termux/files/usr/bin/bash

# ============================================================
# A18 RELEASE_0002 — WRITER FORENSIC v2
# Purpose:
#   Read-only forensic audit of writer authority around
#   RELEASE_0002 commercial artifacts.
#
# IMPORTANT:
#   This script MUST NOT modify project files.
#   It writes only to stdout/stderr.
#
# Expected canonical artifacts:
#   data/market_validation/releases/release_0002/release.json
#   data/market_validation/deals/release_0002/deal.json
#   data/market_validation/contracts/release_0002/contract.json
#   data/market_validation/invoices/release_0002/invoice.json
#   data/market_validation/payments/release_0002/payment.json
# ============================================================

set -u

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." 2>/dev/null && pwd)"

MODULES_DIR="$PROJECT_ROOT/modules"
SCRIPTS_DIR="$PROJECT_ROOT/scripts"

RELEASE_ROOT="$PROJECT_ROOT/data/market_validation"

CANONICAL_RELEASE="$RELEASE_ROOT/releases/release_0002/release.json"
CANONICAL_DEAL="$RELEASE_ROOT/deals/release_0002/deal.json"
CANONICAL_CONTRACT="$RELEASE_ROOT/contracts/release_0002/contract.json"
CANONICAL_INVOICE="$RELEASE_ROOT/invoices/release_0002/invoice.json"
CANONICAL_PAYMENT="$RELEASE_ROOT/payments/release_0002/payment.json"

TMP_DIR="${TMPDIR:-/data/data/com.termux/files/usr/tmp}"

PASS_COUNT=0
WARN_COUNT=0
FAIL_COUNT=0

pass() {
    PASS_COUNT=$((PASS_COUNT + 1))
    printf '[PASS] %s\n' "$*"
}

warn() {
    WARN_COUNT=$((WARN_COUNT + 1))
    printf '[WARN] %s\n' "$*" >&2
}

fail() {
    FAIL_COUNT=$((FAIL_COUNT + 1))
    printf '[FAIL] %s\n' "$*" >&2
}

section() {
    printf '\n'
    printf '%s\n' "============================================================"
    printf '%s\n' "$*"
    printf '%s\n' "============================================================"
}

subsection() {
    printf '\n'
    printf '%s\n' "--- $* ---"
}

# ------------------------------------------------------------
# Basic environment
# ------------------------------------------------------------

section "A18 RELEASE_0002 — WRITER FORENSIC v2"

printf 'PROJECT_ROOT: %s\n' "$PROJECT_ROOT"
printf 'DATE: %s\n' "$(date '+%Y-%m-%d %H:%M:%S %z')"
printf 'USER: %s\n' "${USER:-unknown}"
printf 'SHELL: %s\n' "${SHELL:-unknown}"

if [ ! -d "$PROJECT_ROOT" ]; then
    fail "Project root does not exist: $PROJECT_ROOT"
    exit 1
fi

if [ ! -d "$MODULES_DIR" ]; then
    fail "Missing modules directory: $MODULES_DIR"
fi

if [ ! -d "$SCRIPTS_DIR" ]; then
    fail "Missing scripts directory: $SCRIPTS_DIR"
fi

# ------------------------------------------------------------
# 1. CANONICAL ARTIFACT EXISTENCE
# ------------------------------------------------------------

section "1. CANONICAL RELEASE_0002 ARTIFACTS"

CANONICAL_FILES=(
    "$CANONICAL_RELEASE"
    "$CANONICAL_DEAL"
    "$CANONICAL_CONTRACT"
    "$CANONICAL_INVOICE"
    "$CANONICAL_PAYMENT"
)

for f in "${CANONICAL_FILES[@]}"; do
    if [ -f "$f" ]; then
        size="$(wc -c < "$f" 2>/dev/null || printf '0')"
        printf '[FOUND] %s (%s bytes)\n' "${f#$PROJECT_ROOT/}" "$size"
        pass "Canonical artifact exists: ${f#$PROJECT_ROOT/}"
    else
        fail "Canonical artifact missing: ${f#$PROJECT_ROOT/}"
    fi
done

# ------------------------------------------------------------
# 2. CANONICAL REFERENCES
# ------------------------------------------------------------

section "2. CANONICAL ARTIFACT REFERENCES"

CANONICAL_PATTERN='data/market_validation/(releases|deals|contracts|invoices|payments)/release_0002'

canonical_refs="$(
    grep -R -n -E \
        "$CANONICAL_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        --include='*.sh' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$canonical_refs" ]; then
    printf '%s\n' "$canonical_refs"
    pass "Canonical release_0002 references found."
else
    warn "No literal canonical release_0002 references found in modules/scripts."
fi

# ------------------------------------------------------------
# 3. DIRECT FILE WRITERS
# ------------------------------------------------------------

section "3. DIRECT FILE WRITERS"

DIRECT_WRITE_PATTERN='(\.write_text|\.write_bytes|\.replace|\.rename|\.unlink|\.mkdir)\('

direct_writers="$(
    grep -R -n -E \
        "$DIRECT_WRITE_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        --include='*.sh' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$direct_writers" ]; then
    printf '%s\n' "$direct_writers"
else
    printf '%s\n' "No direct writers found."
fi

# ------------------------------------------------------------
# 4. JSON SERIALIZATION WRITERS
# ------------------------------------------------------------

section "4. JSON SERIALIZATION / PERSISTENCE WRITERS"

JSON_WRITE_PATTERN='(json\.dump|json\.dumps|write_json|save_json|atomic_write|dump_json)'

json_writers="$(
    grep -R -n -E \
        "$JSON_WRITE_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        --include='*.sh' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$json_writers" ]; then
    printf '%s\n' "$json_writers"
else
    printf '%s\n' "No JSON writers found."
fi

# ------------------------------------------------------------
# 5. RELEASE_0002 WRITER CANDIDATES
# ------------------------------------------------------------

section "5. RELEASE_0002 WRITER CANDIDATES"

WRITER_CANDIDATE_PATTERN='(release_0002|release_dir|release_path|deal_path|contract_path|invoice_path|payment_path)'

writer_candidates="$(
    grep -R -l -E \
        "$WRITER_CANDIDATE_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        --include='*.sh' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$writer_candidates" ]; then
    printf '%s\n' "$writer_candidates"
else
    printf '%s\n' "No RELEASE_0002 writer candidates found."
fi

# ------------------------------------------------------------
# 6. TARGETED FORENSIC MATCHES
# ------------------------------------------------------------

section "6. TARGETED RELEASE_0002 WRITE MATCHES"

TARGETED_PATTERN='(release_0002|release_dir|release_path|deal_path|contract_path|invoice_path|payment_path).*(write_text|write_bytes|json\.dump|write_json|save_json)|((write_text|write_bytes|json\.dump|write_json|save_json).*(release_0002|release_dir|release_path|deal_path|contract_path|invoice_path|payment_path))'

targeted_matches="$(
    grep -R -n -E \
        "$TARGETED_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        --include='*.sh' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$targeted_matches" ]; then
    printf '%s\n' "$targeted_matches"
    warn "Potential RELEASE_0002 writers require manual authority review."
else
    pass "No direct same-line RELEASE_0002 writer matches found."
fi

# ------------------------------------------------------------
# 7. DUPLICATE COMMERCIAL MODULES
# ------------------------------------------------------------

section "7. DUPLICATE COMMERCIAL MODULES"

DUP_FOUND=0

for f in "$MODULES_DIR"/a18_market_validation/commercial_*.py; do

    [ -f "$f" ] || continue

    base="$(basename "$f")"
    dup="$MODULES_DIR/commercial/$base"

    if [ -f "$dup" ]; then
        DUP_FOUND=1

        hash_a="$(sha256sum "$f" | awk '{print $1}')"
        hash_b="$(sha256sum "$dup" | awk '{print $1}')"

        printf '\nDUPLICATE: %s\n' "$base"
        printf '  A: %s\n' "${f#$PROJECT_ROOT/}"
        printf '  B: %s\n' "${dup#$PROJECT_ROOT/}"
        printf '  SHA256 A: %s\n' "$hash_a"
        printf '  SHA256 B: %s\n' "$hash_b"

        if [ "$hash_a" = "$hash_b" ]; then
            printf '  RESULT: IDENTICAL\n'
            warn "Duplicate identical commercial module: $base"
        else
            printf '  RESULT: DIFFERENT\n'
            fail "Duplicate divergent commercial module: $base"
        fi
    fi
done

if [ "$DUP_FOUND" -eq 0 ]; then
    pass "No duplicate commercial modules detected."
fi

# ------------------------------------------------------------
# 8. IMPORT GRAPH
# ------------------------------------------------------------

section "8. COMMERCIAL IMPORT GRAPH"

IMPORT_PATTERN='from .*commercial_|import .*commercial_'

imports="$(
    grep -R -n -E \
        "$IMPORT_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$imports" ]; then
    printf '%s\n' "$imports"
else
    printf '%s\n' "No commercial_* imports detected."
fi

# ------------------------------------------------------------
# 9. GIT TRACKED WRITERS
# ------------------------------------------------------------

section "9. GIT TRACKED WRITERS"

if git -C "$PROJECT_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then

    tracked_writers="$(
        git -C "$PROJECT_ROOT" ls-files \
            'modules/*.py' \
            'modules/**/*.py' \
            'scripts/*.py' \
            'scripts/*.sh' \
            2>/dev/null \
        | sort \
        | while IFS= read -r f; do

            [ -f "$PROJECT_ROOT/$f" ] || continue

            if grep -q -E \
                '(write_text|write_bytes|json\.dump|write_json|save_json|atomic_write|dump_json)' \
                "$PROJECT_ROOT/$f" \
                2>/dev/null; then
                printf '%s\n' "$f"
            fi

        done
    )"

    if [ -n "$tracked_writers" ]; then
        printf '%s\n' "$tracked_writers"
    else
        printf '%s\n' "No Git-tracked writers found."
    fi

    pass "Git writer inventory completed."

else
    warn "Project is not detected as a Git work tree."
fi

# ------------------------------------------------------------
# 10. GIT STATUS — READ ONLY
# ------------------------------------------------------------

section "10. GIT STATUS"

if git -C "$PROJECT_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then

    git_status="$(git -C "$PROJECT_ROOT" status --short 2>/dev/null || true)"

    if [ -n "$git_status" ]; then
        printf '%s\n' "$git_status"
        warn "Working tree contains uncommitted/untracked changes."
    else
        pass "Git working tree clean."
    fi

    printf '\nHEAD: '
    git -C "$PROJECT_ROOT" rev-parse --short HEAD 2>/dev/null || printf 'UNKNOWN'
    printf '\n'

fi

# ------------------------------------------------------------
# 11. CANONICAL JSON VALIDATION
# ------------------------------------------------------------

section "11. CANONICAL JSON VALIDATION"

if command -v python3 >/dev/null 2>&1; then

    for f in "${CANONICAL_FILES[@]}"; do

        if [ ! -f "$f" ]; then
            continue
        fi

        if python3 - "$f" <<'PY'
import json
import sys

path = sys.argv[1]

try:
    with open(path, "r", encoding="utf-8") as fh:
        json.load(fh)
except Exception as exc:
    print(f"INVALID JSON: {path}: {exc}")
    raise SystemExit(1)

print(f"VALID JSON: {path}")
PY
        then
            pass "Valid JSON: ${f#$PROJECT_ROOT/}"
        else
            fail "Invalid JSON: ${f#$PROJECT_ROOT/}"
        fi

    done

else
    warn "python3 unavailable; JSON validation skipped."
fi

# ------------------------------------------------------------
# 12. CANONICAL HASHES
# ------------------------------------------------------------

section "12. CANONICAL SHA256 HASHES"

for f in "${CANONICAL_FILES[@]}"; do

    if [ -f "$f" ]; then
        sha256sum "$f"
    else
        printf '[MISSING] %s\n' "${f#$PROJECT_ROOT/}"
    fi

done

# ------------------------------------------------------------
# 13. RELEASE_0002 DIRECTORY INVENTORY
# ------------------------------------------------------------

section "13. RELEASE_0002 DIRECTORY INVENTORY"

for d in \
    "$RELEASE_ROOT/releases/release_0002" \
    "$RELEASE_ROOT/deals/release_0002" \
    "$RELEASE_ROOT/contracts/release_0002" \
    "$RELEASE_ROOT/invoices/release_0002" \
    "$RELEASE_ROOT/payments/release_0002"
do

    if [ -d "$d" ]; then
        printf '\n[%s]\n' "${d#$PROJECT_ROOT/}"
        find "$d" -maxdepth 1 -type f -print 2>/dev/null | sort
    else
        warn "Directory missing: ${d#$PROJECT_ROOT/}"
    fi

done

# ------------------------------------------------------------
# 14. RELEASE_0002 FILE OWNERSHIP / PERMISSIONS
# ------------------------------------------------------------

section "14. CANONICAL FILE METADATA"

for f in "${CANONICAL_FILES[@]}"; do

    if [ -f "$f" ]; then

        printf '\n%s\n' "${f#$PROJECT_ROOT/}"

        stat "$f" 2>/dev/null || {
            ls -l "$f" 2>/dev/null || true
        }

    fi

done

# ------------------------------------------------------------
# 15. FORBIDDEN / SUSPICIOUS WRITERS
# ------------------------------------------------------------

section "15. SUSPICIOUS WRITER PATTERNS"

SUSPICIOUS_PATTERN='(open\([^)]*,[[:space:]]*["'\'']w|open\([^)]*,[[:space:]]*["'\'']a|Path\([^)]*\)\.write_text|Path\([^)]*\)\.write_bytes|shutil\.move|shutil\.copy|os\.rename|os\.remove|os\.unlink)'

suspicious="$(
    grep -R -n -E \
        "$SUSPICIOUS_PATTERN" \
        "$MODULES_DIR" \
        "$SCRIPTS_DIR" \
        --include='*.py' \
        2>/dev/null \
    | grep -v '__pycache__' \
    | sort || true
)"

if [ -n "$suspicious" ]; then
    printf '%s\n' "$suspicious"
    warn "Suspicious generic persistence patterns detected."
else
    pass "No additional suspicious writer patterns detected."
fi

# ------------------------------------------------------------
# 16. RELEASE_0002 NAME COLLISION SEARCH
# ------------------------------------------------------------

section "16. RELEASE_0002 NAME COLLISION SEARCH"

release_files="$(
    find "$PROJECT_ROOT" \
        -type f \
        -path '*release_0002*' \
        -not -path '*/.git/*' \
        -not -path '*/__pycache__/*' \
        2>/dev/null \
    | sort || true
)"

if [ -n "$release_files" ]; then
    printf '%s\n' "$release_files"
else
    warn "No files/directories containing release_0002 found."
fi

# ------------------------------------------------------------
# 17. FINAL AUTHORITY ASSESSMENT
# ------------------------------------------------------------

section "17. FINAL WRITER AUTHORITY ASSESSMENT"

printf 'PASS: %s\n' "$PASS_COUNT"
printf 'WARN: %s\n' "$WARN_COUNT"
printf 'FAIL: %s\n' "$FAIL_COUNT"

printf '\n'

if [ "$FAIL_COUNT" -gt 0 ]; then

    printf '%s\n' "RESULT: FAIL"
    printf '%s\n' "WRITER AUTHORITY GATE: NOT PASSED"
    printf '%s\n' "Action: investigate FAIL items before accepting RELEASE_0002."

    exit 2

elif [ "$WARN_COUNT" -gt 0 ]; then

    printf '%s\n' "RESULT: PASS_WITH_WARNINGS"
    printf '%s\n' "WRITER AUTHORITY GATE: CONDITIONAL"
    printf '%s\n' "Action: review WARN items; no project files were modified."

    exit 0

else

    printf '%s\n' "RESULT: PASS"
    printf '%s\n' "WRITER AUTHORITY GATE: PASSED"
    printf '%s\n' "No project files were modified."

    exit 0

fi
