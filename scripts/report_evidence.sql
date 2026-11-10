.mode box
.headers on

SELECT '=== 1. EVIDENCE CHAIN ===' AS section;
SELECT seq, act_id, node_id,
       substr(prev_hash,1,16)  || '…' AS prev,
       substr(entry_hash,1,16) || '…' AS entry,
       CASE
         WHEN signature IS NULL THEN 'unsigned'
         WHEN signature LIKE 'ed25519:%' THEN 'ed25519'
         ELSE 'hmac'
       END AS sig
FROM evidence_log ORDER BY seq;

SELECT '=== 2. PATTERN SIGNALS ===' AS section;
SELECT signal_id, act_id, outcome, amount_kzt,
       substr(created_at,1,19) AS at
FROM pattern_signals ORDER BY signal_id;

SELECT '=== 3. ADAPTIVE THRESHOLDS ===' AS section;
SELECT pattern_id, baseline_norm, current_threshold,
       round((current_threshold - baseline_norm) / baseline_norm * 100, 2) AS delta_pct,
       success_count, dispute_count
FROM pattern_weights;

SELECT '=== 4. INCIDENTS (FTS-backed) ===' AS section;
SELECT id, incident_date, event_category, responsible_person
FROM ktz_incidents ORDER BY incident_date DESC;
