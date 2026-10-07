-- Контур 24/24 — закрытие SCHEMA_MISSING
CREATE TABLE IF NOT EXISTS agro_fields (
  field_id TEXT PRIMARY KEY,
  region TEXT NOT NULL DEFAULT 'Kostanay',
  crop_type TEXT NOT NULL DEFAULT 'wheat',
  area_ha REAL NOT NULL DEFAULT 0,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agro_water_telemetry (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  field_id TEXT NOT NULL REFERENCES agro_fields(field_id),
  soil_moisture_pct REAL NOT NULL,
  ndvi_index REAL NOT NULL,
  water_deficit_pct REAL NOT NULL,
  recorded_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chp_heating_telemetry (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  station_id TEXT NOT NULL,
  wear_and_tear_pct REAL NOT NULL,
  failure_probability_pct REAL NOT NULL,
  vibration_velocity_mms REAL NOT NULL,
  prevented_loss_kzt_m REAL NOT NULL DEFAULT 0,
  recorded_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS power_tariff_optimization (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  object_id TEXT NOT NULL,
  monthly_consumption_kwh REAL NOT NULL DEFAULT 0,
  monthly_savings_kzt_m REAL NOT NULL DEFAULT 0,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cbam_metallurgy_registry (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  lot_id TEXT NOT NULL,
  volume_tons REAL NOT NULL DEFAULT 0,
  specific_emissions_tco2_per_ton REAL NOT NULL,
  eu_benchmark_tco2_per_ton REAL NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS critical_minerals_registry (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  deposit_id TEXT NOT NULL,
  reserves_tons REAL NOT NULL DEFAULT 0,
  estimated_capex_usd_m REAL NOT NULL DEFAULT 0,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
