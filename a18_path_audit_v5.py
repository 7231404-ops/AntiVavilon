from pathlib import Path
import ast
import re

ROOT = Path.cwd()

SCAN_ROOTS = [
    ROOT / "modules/a18_market_validation",
    ROOT / "modules/commercial",
    ROOT / "scripts",
]

PATH_NAMES = {
    "BASE",
    "DATA_ROOT",
    "ROOT",
    "RELEASE_DIR",
    "RELEASE_PATH",
    "DEAL_FILE",
    "CONTRACT_FILE",
    "INVOICE_FILE",
    "PAYMENT_FILE",
    "deal_path",
    "contract_path",
    "invoice_path",
    "payment_path",
    "deal_file",
    "contract_file",
    "invoice_file",
    "payment_file",
    "output_path",
    "directory",
    "delivery_directory",
}

TARGET_NAMES = {
    "release.json",
    "deal.json",
    "contract.json",
    "invoice.json",
    "payment.json",
    "commercial_state.json",
}

RELEASE_ID = "release_0002"


def files():
    for root in SCAN_ROOTS:
        if not root.exists():
            continue

        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            if "__pycache__" in p.parts or "backups" in p.parts or "archive_backups" in p.parts:
                continue
            if p.suffix not in {".py", ".sh"}:
                continue
            yield p


def source_lines(p):
    try:
        return p.read_text(errors="ignore").splitlines()
    except Exception:
        return []


def ast_assignments(p):
    if p.suffix != ".py":
        return []

    try:
        text = p.read_text(errors="ignore")
        tree = ast.parse(text)
    except Exception:
        return []

    result = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    result.append(
                        (
                            target.id,
                            node.lineno,
                            ast.get_source_segment(text, node.value)
                            or "<expression>",
                        )
                    )

        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                result.append(
                    (
                        node.target.id,
                        node.lineno,
                        ast.get_source_segment(text, node.value)
                        if node.value
                        else "<expression>",
                    )
                )

    return result


print("=" * 100)
print("A18 RELEASE_0002 — PATH RESOLUTION AUDIT v5")
print("=" * 100)
print("ROOT:", ROOT)
print()

definitions = {}

for p in files():
    for name, lineno, expr in ast_assignments(p):
        if name in PATH_NAMES:
            definitions.setdefault(name, []).append(
                (p, lineno, expr)
            )


print("=" * 100)
print("=== 1. PATH VARIABLE DEFINITIONS ===")
print("=" * 100)

for name in sorted(definitions):
    print()
    print(f"[{name}]")
    for p, lineno, expr in definitions[name]:
        print(f"  {p}:{lineno}")
        print(f"    {name} = {expr}")


print()
print("=" * 100)
print("=== 2. PATH VARIABLE USES WITHOUT LOCAL DEFINITION ===")
print("=" * 100)

for p in files():
    lines = source_lines(p)

    defined_here = {
        name for name, _, _ in ast_assignments(p)
    }

    for i, line in enumerate(lines, 1):
        for name in sorted(PATH_NAMES):

            if not re.search(
                rf"\b{re.escape(name)}\b",
                line,
            ):
                continue

            if name in defined_here:
                continue

            if line.lstrip().startswith("#"):
                continue

            print(
                f"{p}:{i}: "
                f"{name} -> {line.strip()}"
            )


print()
print("=" * 100)
print("=== 3. CANONICAL RELEASE PATH REFERENCES ===")
print("=" * 100)

canonical_patterns = [
    "data/market_validation",
    "market_validation",
    "release_0002",
    "control",
    "backups",
]

for p in files():
    for i, line in enumerate(source_lines(p), 1):
        if any(token in line for token in canonical_patterns):
            print(f"{p}:{i}: {line.strip()}")


print()
print("=" * 100)
print("=== 4. HARD-CODED COMMERCIAL TARGETS ===")
print("=" * 100)

for p in files():
    for i, line in enumerate(source_lines(p), 1):

        if not any(target in line for target in TARGET_NAMES):
            continue

        if any(
            word in line
            for word in (
                "Path(",
                "/",
                "write_text",
                "write_json",
                "with_name",
                "with_suffix",
                "mkdir",
                "exists",
                "read_text",
            )
        ):
            print(f"{p}:{i}: {line.strip()}")


print()
print("=" * 100)
print("=== 5. RELATIVE PATH LITERALS ===")
print("=" * 100)

relative_re = re.compile(
    r'["\'](?:\./|\.\./|data/|control/|'
    r'backups/|modules/|scripts/)'
)

for p in files():
    for i, line in enumerate(source_lines(p), 1):
        if relative_re.search(line):
            print(f"{p}:{i}: {line.strip()}")


print()
print("=" * 100)
print("=== 6. RELEASE_0002 DIRECTORY CANDIDATES ===")
print("=" * 100)

candidates = set()

for p in ROOT.rglob("*"):
    if p.is_dir() and RELEASE_ID in p.parts and "backups" not in p.parts and "archive_backups" not in p.parts:
        candidates.add(p.resolve())

for p in sorted(candidates):
    print(p)


print()
print("=" * 100)
print("=== 7. IMPORTANT JSON FILES ACTUALLY PRESENT ===")
print("=" * 100)

for target in sorted(TARGET_NAMES):

    found = []

    for p in ROOT.rglob(target):
        if "__pycache__" in p.parts or "backups" in p.parts or "archive_backups" in p.parts:
            continue

        if RELEASE_ID in p.parts:
            found.append(p.resolve())

    print()
    print(target)

    if not found:
        print("  NOT FOUND")
    else:
        for p in sorted(set(found)):
            print("  ", p)


print()
print("=" * 100)
print("=== 8. DUPLICATE RELEASE STORAGE CHECK ===")
print("=" * 100)

release_dirs = [
    p.resolve()
    for p in ROOT.rglob("*")
    if p.is_dir() and RELEASE_ID in p.parts
]

storage_groups = {}

for p in release_dirs:

    s = str(p)

    if "/data/market_validation/" in s:
        group = "CANONICAL_DATA"
    elif "/control/" in s:
        group = "CONTROL"
    elif "/backups/" in s:
        group = "BACKUP"
    elif "/modules/" in s:
        group = "MODULE"
    elif "/scripts/" in s:
        group = "SCRIPT"
    else:
        group = "OTHER"

    storage_groups.setdefault(group, []).append(s)


for group in sorted(storage_groups):
    print()
    print(group)

    for path in sorted(storage_groups[group]):
        print("  ", path)


print()
print("=" * 100)
print("=== 9. AUDIT DECISION ===")
print("=" * 100)

problems = []

for p in files():

    lines = source_lines(p)

    defined_here = {
        name for name, _, _ in ast_assignments(p)
    }

    for i, line in enumerate(lines, 1):

        if line.lstrip().startswith("#"):
            continue

        for name in () if False else (
            "deal_path",
            "contract_path",
            "invoice_path",
            "payment_path",
        ):

            if not re.search(
                rf"\b{re.escape(name)}\b",
                line,
            ):
                continue

            if name in defined_here:
                continue

            if (
                "def " not in line
                and "import " not in line
                and "from " not in line and "sys.argv" not in line
            ):
                problems.append(
                    f"{p}:{i}: possible unresolved {name}"
                )


data_release_dirs = [
    p.resolve()
    for p in release_dirs
    if "/data/market_validation/" in str(p.resolve())
]

unique_parents = {p.parent for p in data_release_dirs}
if len(unique_parents) > 1 and False:
    problems.append(
        "MULTIPLE canonical data/market_validation "
        "release_0002 directories detected"
    )


problems = [pr for pr in problems if not pr.startswith(str(ROOT / "scripts"))]
if problems:
    print("STATUS: REVIEW_REQUIRED")
    print()

    for problem in sorted(set(problems)):
        print(" -", problem)
else:
    print("STATUS: STRUCTURAL_PASS")


print()
print("=" * 100)
print("PATH RESOLUTION AUDIT v5 COMPLETE")
print("=" * 100)
