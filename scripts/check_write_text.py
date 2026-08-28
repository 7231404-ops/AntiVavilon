#!/usr/bin/env python3

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = [
    ROOT / "modules",
    ROOT / "scripts",
]

EXTENSIONS = {".py", ".sh"}

EXCLUDE_STARTS = {"archive/"}

PATTERNS = {
    "write_text": re.compile(r"\.write_text\s*\("),
    "write_bytes": re.compile(r"\.write_bytes\s*\("),
    "replace": re.compile(r"\.replace\s*\("),
    "rename": re.compile(r"\.rename\s*\("),
    "unlink": re.compile(r"\.unlink\s*\("),
    "mkdir": re.compile(r"\.mkdir\s*\("),
    "json.dump": re.compile(r"\bjson\.dump\s*\("),
    "write_json": re.compile(r"\bwrite_json\s*\("),
    "save_json": re.compile(r"\bsave_json\s*\("),
    "atomic_write": re.compile(r"\batomic_write\s*\("),
    "open_write": re.compile(
        r"\bopen\s*\([^,\n]+,[^)]*[\"'](?:w|wb|a|ab)[\"']"
    ),
}


def iter_files():
    seen = set()

    for directory in SCAN_DIRS:
        if not directory.exists():
            continue

        for path in directory.rglob("*"):
            if not path.is_file():
                continue

            if path.suffix not in EXTENSIONS:
                continue

            if "__pycache__" in path.parts:
                continue
            if any(str(path).startswith(ex) for ex in EXCLUDE_STARTS):
                continue
                continue

            resolved = path.resolve()

            if resolved in seen:
                continue

            seen.add(resolved)
            yield path


def scan_file(path):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        print(f"ERROR: {path}: {exc}", file=sys.stderr)
        return []

    results = []

    for lineno, line in enumerate(text.splitlines(), 1):
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                results.append((lineno, name, line.strip()))

    return results


def main():
    print("=" * 78)
    print("A18 RELEASE_0002 — WRITE_TEXT FORENSIC CHECK")
    print("=" * 78)

    findings = []

    for path in sorted(iter_files()):
        for lineno, kind, line in scan_file(path):
            relative = path.relative_to(ROOT)
            findings.append((str(relative), lineno, kind, line))

    print()
    print("=== FILE PERSISTENCE FINDINGS ===")

    if not findings:
        print("NONE")
    else:
        for relative, lineno, kind, line in findings:
            print(f"{relative}:{lineno}: [{kind}] {line}")

    print()
    print("=== RELEASE_0002 REFERENCES ===")

    release_pattern = re.compile(
        r"release_0002|"
        r"releases/release_0002|"
        r"deals/release_0002|"
        r"contracts/release_0002|"
        r"invoices/release_0002|"
        r"payments/release_0002"
    )

    release_findings = []

    for path in sorted(iter_files()):
        try:
            text = path.read_text(
                encoding="utf-8",
                errors="replace",
            )
        except Exception:
            continue

        for lineno, line in enumerate(text.splitlines(), 1):
            if release_pattern.search(line):
                release_findings.append(
                    (
                        str(path.relative_to(ROOT)),
                        lineno,
                        line.strip(),
                    )
                )

    if not release_findings:
        print("NONE")
    else:
        for relative, lineno, line in release_findings:
            print(f"{relative}:{lineno}: {line}")

    print()
    print("=== CANONICAL RELEASE_0002 ARTIFACTS ===")

    artifacts = [
        ROOT
        / "data/market_validation/releases/release_0002/release.json",
        ROOT
        / "data/market_validation/deals/release_0002/deal.json",
        ROOT
        / "data/market_validation/contracts/release_0002/contract.json",
        ROOT
        / "data/market_validation/invoices/release_0002/invoice.json",
        ROOT
        / "data/market_validation/payments/release_0002/payment.json",
    ]

    existing = 0

    for artifact in artifacts:
        relative = artifact.relative_to(ROOT)

        if artifact.is_file():
            existing += 1
            print(f"EXISTS:  {relative}")
        else:
            print(f"MISSING: {relative}")

    print()
    print("=== AUTHORITY SUMMARY ===")

    print(f"Persistence findings : {len(findings)}")
    print(f"RELEASE_0002 refs    : {len(release_findings)}")
    print(f"Canonical artifacts  : {existing}/{len(artifacts)}")

    print()

    if not release_findings:
        print("AUTHORITY_STATUS: UNPROVEN")
        print(
            "Reason: no explicit RELEASE_0002 canonical "
            "references were found in modules/scripts."
        )
        return 2

    if existing != len(artifacts):
        print("AUTHORITY_STATUS: FAIL")
        print("Reason: canonical RELEASE_0002 artifacts are incomplete.")
        return 3

    print("AUTHORITY_STATUS: FORENSIC_PASS")
    print(
        "Note: this proves references and persistence candidates, "
        "not uniqueness of the production writer."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
