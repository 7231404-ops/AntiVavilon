.mode box
.headers on

SELECT dept, count(*) AS n FROM ktz_incidents GROUP BY dept ORDER BY n DESC;

SELECT responsible_person, count(*) AS n FROM ktz_incidents
GROUP BY responsible_person ORDER BY n DESC;

SELECT event_category, count(*) AS n FROM ktz_incidents
GROUP BY event_category ORDER BY n DESC;

SELECT substr(incident_date,1,7) AS month, count(*) AS n
FROM ktz_incidents GROUP BY month ORDER BY month DESC;

SELECT id, incident_date, event_category FROM ktz_incidents
 WHERE incident_date >= '2026-10-01' AND incident_date < '2026-11-01'
 ORDER BY incident_date;

SELECT dept, substr(incident_date,1,7) AS month, count(*) AS n
 FROM ktz_incidents GROUP BY dept, month ORDER BY dept, month;
