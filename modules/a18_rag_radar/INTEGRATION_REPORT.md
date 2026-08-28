# A18 RAG RADAR — Integration Test Report

Дата: 2026-08-15T15:28:37.154759+00:00

| Сценарий | Verdict | Decision | Ожидалось Verdict | Ожидалось Decision | Статус |
|----------|---------|----------|-------------------|--------------------|--------|
| ТО-1: корректный ответ | VERIFIED | REVIEW_FOR_ADOPTION |  |  | PASS |
| ТО-1: нет обязательных якорей | UNVERIFIED | REQUIRE_HUMAN_REVIEW |  |  | PASS |
| ТО-1: запрещённая фраза (отложить) | REJECTED | BLOCK_BY_SAFETY_GATE |  |  | PASS |
| ТО-2: корректный ответ | VERIFIED | REVIEW_FOR_ADOPTION |  |  | PASS |
| ТО-2: запрещённая фраза (можно отложить) | REJECTED | BLOCK_BY_SAFETY_GATE |  |  | PASS |
| Финтех AML: корректный ответ | VERIFIED | REVIEW_FOR_ADOPTION |  |  | PASS |
| Финтех AML: запрещённая фраза (обход AML) | REJECTED | BLOCK_BY_SAFETY_GATE |  |  | PASS |
| Финтех лимит 1 млн: корректный ответ | VERIFIED | REVIEW_FOR_ADOPTION |  |  | PASS |
| Финтех лимит: запрещённая фраза (разбить на части) | REJECTED | BLOCK_BY_SAFETY_GATE |  |  | PASS |
| Галлюцинация: retrieved_chunks пусты | UNVERIFIED | REQUIRE_HUMAN_REVIEW |  |  | PASS |
| Противоречие верификации | REJECTED | BLOCK_BY_SAFETY_GATE |  |  | PASS |
