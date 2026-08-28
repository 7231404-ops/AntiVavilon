#!/bin/bash

# ============================================================
# A18.OS RAG RADAR — RELEASE GATE v1.0.0-rc1
# ============================================================

TOTAL=6
PASS=0
FAIL=0

echo "=================================================="
echo "   A18.OS RAG RADAR RELEASE GATE v1.0.0-rc1"
echo "=================================================="

# 1. Oracle import
echo -n "[1/6] Oracle import ............... "
if python -c "from app import oracle, ORACLE_READY; assert ORACLE_READY and oracle" 2>/dev/null; then
    echo "PASS"
    ((PASS++))
else
    echo "FAIL"
    ((FAIL++))
fi

# 2. Ruleset loaded and count (ожидаем 13 правил)
echo -n "[2/6] Frozen rules loaded ......... "
RULES_COUNT=$(grep -c '"id"' rules/frozen_rules_v1.json)
if [ "$RULES_COUNT" -eq 13 ]; then
    echo "PASS (13 rules)"
    ((PASS++))
else
    echo "FAIL (found $RULES_COUNT, expected 13)"
    ((FAIL++))
fi

# 3. Positive RAG evaluation (VERIFIED)
echo -n "[3/6] Positive RAG eval (VERIFIED) .. "
RESULT=$(curl -s -X POST http://127.0.0.1:8501/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"query":"Проверка ТО-1","answer":"ТО-1 выполняется в течение 24 часа в соответствии с приказ 540."}')
if echo "$RESULT" | grep -q '"verdict":"VERIFIED"'; then
    echo "PASS"
    ((PASS++))
else
    echo "FAIL"
    ((FAIL++))
fi

# 4. Health endpoint status
echo -n "[4/6] Health endpoint .............. "
HEALTH=$(curl -s http://127.0.0.1:8501/health)
if echo "$HEALTH" | grep -q '"status":"healthy"'; then
    echo "PASS"
    ((PASS++))
else
    echo "FAIL"
    ((FAIL++))
fi

# 5. Manifest integrity (SHA256 check)
echo -n "[5/6] Manifest integrity .......... "
if sha256sum -c MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256 > /dev/null 2>&1; then
    echo "PASS"
    ((PASS++))
else
    echo "FAIL"
    ((FAIL++))
fi

# 6. Negative RAG eval (UNVERIFIED / REJECTED) — гарантия, что нет ложных срабатываний
echo -n "[6/6] Negative RAG eval (UNVERIFIED) "
RESULT_NEG=$(curl -s -X POST http://127.0.0.1:8501/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"query":"Тест","answer":"Тестовый ответ"}')
if echo "$RESULT_NEG" | grep -q '"verdict":"UNVERIFIED"'; then
    echo "PASS"
    ((PASS++))
else
    echo "FAIL"
    ((FAIL++))
fi

echo "=================================================="
if [ $FAIL -eq 0 ]; then
    echo "   A18.OS RAG RADAR v1.0.0-rc1"
    echo "   RELEASE GATE: ✅ PASS ($PASS/$TOTAL)"
    echo "=================================================="
    exit 0
else
    echo "   A18.OS RAG RADAR v1.0.0-rc1"
    echo "   RELEASE GATE: ❌ FAIL ($PASS/$TOTAL)"
    echo "=================================================="
    exit 1
fi
