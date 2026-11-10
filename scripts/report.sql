.mode box
.headers on
SELECT dept, count(*) AS n FROM ktz_incidents GROUP BY dept ORDER BY n DESC;
