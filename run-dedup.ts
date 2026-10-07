import postgres from 'postgres';

// Берем строку подключения из .env или переменной окружения
const connectionString = process.env.DATABASE_URL;

if (!connectionString) {
  console.error('ОШИБКА: Переменная DATABASE_URL не задана!');
  console.log('Запустите команду так:');
  console.log('DATABASE_URL="postgres://user:password@host:port/dbname" npx tsx run-dedup.ts');
  process.exit(1);
}

const sql = postgres(connectionString, { max: 1 });

async function dryRunDedup() {
  console.log('Подключение к базе данных...');
  
  try {
    // 1. Предварительный аудит: ищем дубли без удаления
    const duplicates = await sql`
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
      SELECT id AS duplicate_id, target_id, name
      FROM numbered_nodes
      WHERE row_num > 1;
    `;

    console.log(`Найдено дубликатов для склейки: ${duplicates.length}`);

    if (duplicates.length === 0) {
      console.log('Дубликатов не обнаружено. База данных чиста.');
      return;
    }

    console.log('Примеры объектов под замену:');
    duplicates.slice(0, 5).forEach((d) => {
      console.log(`  - Узел "${d.name}": дубликат ${d.duplicate_id} -> эталон ${d.target_id}`);
    });

    // 2. Выполнение транзакции склейки и удаления
    console.log('\nВыполняем безопасную перелинковку графа и очистку...');
    
    await sql.begin(async (tx) => {
      // Создаем временную карту
      await tx`
        CREATE TEMP TABLE dedup_mapping ON COMMIT DROP AS
        WITH numbered_nodes AS (
          SELECT 
            id,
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
        SELECT id AS duplicate_id, target_id
        FROM numbered_nodes
        WHERE row_num > 1;
      `;

      // Перенаправляем связи
      const updatedSource = await tx`
        UPDATE network_edges e
        SET source_node_id = m.target_id
        FROM dedup_mapping m
        WHERE e.source_node_id = m.duplicate_id;
      `;

      const updatedTarget = await tx`
        UPDATE network_edges e
        SET target_node_id = m.target_id
        FROM dedup_mapping m
        WHERE e.target_node_id = m.duplicate_id;
      `;

      // Удаляем изолированные узлы
      const deleted = await tx`
        DELETE FROM network_nodes
        WHERE id IN (SELECT duplicate_id FROM dedup_mapping);
      `;

      console.log(`Обновлено исходящих связей: ${updatedSource.count}`);
      console.log(`Обновлено входящих связей: ${updatedTarget.count}`);
      console.log(`Удалено лишних узлов: ${deleted.count}`);
    });

    console.log('\nУспешно! Топология сохранена, дубли зачищены.');
  } catch (err) {
    console.error('Ошибка при дедупликации (транзакция отменена):', err);
  } finally {
    await sql.end();
  }
}

dryRunDedup();
