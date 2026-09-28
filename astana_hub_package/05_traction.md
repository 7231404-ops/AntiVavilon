# Traction & Evidence

## Подтверждённая оплата (Verified)
- Клиент: Эксплуатационное локомотивное депо Костанай (ТЧ-20)
- Предмет: пилотный аудит Evidence Gate, 14 дней
- Сумма: 50 000 ₸
- Канал оплаты: Kaspi Gold +77785604142
- Доказательство: closed_deals.csv, 2026-09-23
- Акт приёмки: act_intake_tch20.txt, подписан
- Результат пилота: инцидент #204, участок маневровой тяги
  - ФАКТ: 46 часов сверхурочных (ТУ-1 + ТУ-152)
  - РАСЧЁТ: 312 000 ₸ предотвращённых потерь ФОТ

## Активная B2B-воронка (CRM, проверяемая)
- 4 контакта в работе (leads.db):
  - ТОО Казахмыс (@AidynKe) — sent_ok
  - KMG-Digital — sent_offer
  - Geomotive — sent_offer
  - ТОО CASE (@aksholpan_irkenova) — closed_won
- 18 контактов в расширенной B2B-базе (b2b_leads_master.json):
  - ТОО «СарыаркаАвтоПром» (Костанай, машиностроение) — invoiced
  - ТОО «SD Trade In» / Barik.kz (Алматы, логистика)
  - Arbuz.kz (складской хаб)
  - и др.

## Платёжный шлюз
- Kaspi-интеграция валидирована сквозным прогоном
- Готов к приёму коммерческого трафика

## Системные метрики (Evidence Gate PASSED)
- Сейф изолирован: ~/.a18_vault/ (chmod 700)
- Payment writers изолированы: tron_watcher, auto_pay_watcher, legacy_kaspi_gate
- Canonical gate: confirm_pay.py (4 правила)
- Manifest SHA-256: см. 02_isolation_manifest.json
