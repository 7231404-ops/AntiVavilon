import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def python_tree(path):
    return ast.parse(
        (ROOT / path).read_text(encoding="utf-8"),
        filename=str(path),
    )


def called_names(path):
    tree = python_tree(path)
    result = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                result.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                result.add(node.func.attr)

    return result


def imported_modules(path):
    tree = python_tree(path)
    result = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                result.add(alias.name)

        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            result.add(module)

    return result


def test_legacy_gold_gate_is_gone():
    assert not (ROOT / "core" / "gold_gate.py").exists()


def test_legacy_gold_symbols_are_gone_from_runtime_core():
    for path in (ROOT / "core").glob("*.py"):
        text = path.read_text(encoding="utf-8")

        assert "verify_gold" not in text
        assert "GoldGateBlocked" not in text


def test_treasury_is_the_gold_orchestrator():
    text = read("core/treasury_controller.py")

    assert "establish_trusted_gold" in text
    assert "generate_signed_act" in text
    assert "StateMachine.close_paid" in text


def test_treasury_is_the_only_runtime_paid_caller():
    allowed = ROOT / "core" / "treasury_controller.py"

    for path in (ROOT / "core").glob("*.py"):
        if path == allowed:
            continue

        assert "close_paid" not in called_names(path), (
            f"runtime close_paid caller outside TreasuryController: {path}"
        )


def test_manage_has_no_direct_financial_authority():
    text = read("manage.py")

    assert "verify_gold" not in text
    assert "establish_trusted_gold" not in text

    assert 'cmd == "paid"' in text
    assert 'cmd == "act"' in text
    assert 'cmd == "gold"' in text

    assert "BLOCKED: direct PAID command is disabled." in text
    assert "BLOCKED: direct ACT command is disabled." in text
    assert "BLOCKED: direct GOLD command is disabled." in text


def test_ingress_stops_before_paid():
    text = read("core/ingress_adapter.py")

    assert "verify_and_close" in text
    assert "verify_provenance" in text

    assert "close_paid" not in called_names(
        "core/ingress_adapter.py"
    )


def test_trusted_gold_requires_explicit_establishment():
    text = read("core/trusted_gold_gate.py")

    assert "def establish_trusted_gold" in text
    assert "TRUSTED_GOLD_ESTABLISHED" in text
    assert "TrustedGoldGateViolation" in text


def test_act_requires_trusted_gold():
    text = read("core/act_generator.py")

    assert "TRUSTED_GOLD_ESTABLISHED" in text
    assert "def generate_signed_act" in text


def test_paid_requires_trusted_gold():
    text = read("core/evidence_gate.py")

    assert "def close_paid" in text
    assert "TRUSTED_GOLD_ESTABLISHED" in text
    assert "SET stage='PAID'" in text


def test_no_legacy_gold_imports_in_runtime_python():
    for path in ROOT.rglob("*.py"):
        if any(
            part in {".git", "__pycache__", "var"}
            for part in path.parts
        ):
            continue

        imports = imported_modules(path)

        assert "core.gold_gate" not in imports, path

        for module in imports:
            assert not module.endswith(".gold_gate"), path


def test_no_legacy_gold_module_exists():
    matches = list(ROOT.rglob("gold_gate.py"))
    assert matches == []


def test_direct_act_runtime_calls_exist_only_in_treasury():
    allowed = ROOT / "core" / "treasury_controller.py"

    for path in (ROOT / "core").glob("*.py"):
        if path == allowed:
            continue

        assert "generate_signed_act" not in called_names(path), (
            f"runtime generate_signed_act caller outside "
            f"TreasuryController: {path}"
        )


def test_treasury_calls_expected_authorities():
    calls = called_names("core/treasury_controller.py")

    assert "establish_trusted_gold" in calls
    assert "generate_signed_act" in calls
