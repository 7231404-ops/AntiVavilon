/**
 * Скрипт безопасной дедупликации объектов сети.
 * Перепривязывает топологию графа перед удалением дублирующих узлов.
 */

export const DEDUPLICATE_NETWORK_SQL = `
BEGIN;

-- 1. Выделяем дубликаты и эталоны (берем самый свежий по id/дате как целевой)
CREATE TEMP TABLE dedup_mapping ON COMMIT DROP AS
WITH numbered_nodes AS (
  SELECT 
    id,
    name,
    ROW_NUMBER() OVER (
      PARTITION BY name, ROUND(CAST(ST_X(geom) AS numeric), 4), ROUND(CAST(ST_Y(geom) AS numeric), 4)
      ORDER BY id DESC
    ) AS row_num,
    FIRST_VALUE(id) OVER (
      PARTITION BY name, ROUND(CAST(ST_X(geom) AS numeric), 4), ROUND(CAST(ST_Y(geom) AS numeric), 4)
      ORDER BY id DESC
    ) AS target_id
  FROM network_nodes
  WHERE district = 'Городской округ Красногорск'
)
SELECT 
  id AS duplicate_id, 
  target_id
FROM numbered_nodes
WHERE row_num > 1;

-- 2. Перенаправляем начала участков труб на эталонный узел
UPDATE network_edges e
SET source_node_id = m.target_id
FROM dedup_mapping m
WHERE e.source_node_id = m.duplicate_id;

-- 3. Перенаправляем концы участков труб на эталонный узел
UPDATE network_edges e
SET target_node_id = m.target_id
FROM dedup_mapping m
WHERE e.target_node_id = m.duplicate_id;

-- 4. Перенаправляем потребителей/вводы на эталонный узел (если есть)
UPDATE consumers c
SET node_id = m.target_id
FROM dedup_mapping m
WHERE c.node_id = m.duplicate_id;

-- 5. Удаляем дубликаты, которые теперь полностью отвязаны от графа
DELETE FROM network_nodes
WHERE id IN (SELECT duplicate_id FROM dedup_mapping);

COMMIT;
`;

console.log("SQL-скрипт дедупликации готов к накатке через пул соединений.");
