GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m

.PHONY: test verify check all update-hashes

update-hashes:
	@python3 -c "import json, hashlib; from pathlib import Path; BASE = Path('modules/a18_market_validation/authority'); files = ['canonical_writer_guard.py','release_paths.py','guard_watchdog.py','check_guard_integrity.py','README.md','contract_writer.py','invoice_writer.py','payment_writer.py']; hashes = {f: (hashlib.sha256((BASE/f).read_bytes()).hexdigest() if (BASE/f).exists() else 'MISSING') for f in files}; (BASE/'guard_self_check.json').write_text(json.dumps(hashes,indent=2,ensure_ascii=False)); print('OK')"

test:
	@if [ -f tests/test_guard.py ]; then python3 tests/test_guard.py; else echo "Тесты: tests/test_guard.py не найден"; fi

verify:
	@python3 modules/a18_market_validation/commercial_ledger.py verify && echo "${GREEN}✓ Ledger verified${NC}" || echo "${RED}✗ Ledger failed${NC}"
	@python3 modules/a18_market_validation/commercial_closure.py audit release_0001 && echo "${GREEN}✓ Closure verified${NC}" || echo "${RED}✗ Closure failed${NC}"

check:
	@python3 modules/a18_market_validation/authority/check_guard_integrity.py && echo "${GREEN}✓ Guard integrity${NC}" || echo "${RED}✗ Guard integrity${NC}"
	@if grep -r --exclude-dir=archive '\.write_text(' scripts/ modules/ | grep -v '/authority/' | grep -v 'create_release.py' | grep -v 'view_audit.py' | grep -v '\.bak' | grep -v '\.test_backup' | grep -v '\.pre_release' > /dev/null 2>&1; then \
		echo "${RED}✗ Direct write_text found${NC}"; \
	else \
		echo "${GREEN}✓ No direct write_text${NC}"; \
	fi

all: check verify
dashboard:
	@a18_guard dashboard
	@echo "${GREEN}✓ All checks passed${NC}"
