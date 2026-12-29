CREATE TABLE IF NOT EXISTS fp_earthquakes_clean (
  id text NOT NULL,
  event_time_utc timestamp with time zone NOT NULL,
  event_date_utc date NOT NULL,
  event_hour_utc integer NOT NULL,
  day_of_week text NOT NULL,
  magnitude double precision NOT NULL,
  magnitude_category text NOT NULL,
  depth_km double precision NOT NULL,
  depth_category text NOT NULL,
  latitude double precision NOT NULL,
  longitude double precision NOT NULL,
  place text,
  region_country text,
  tsunami integer,
  alert text,
  significance integer,
  event_type text,
  run_id text,
  updated_at timestamp with time zone,
  PRIMARY KEY (id)
);

-- 2. Tabel karantina data yang gagal validasi (append-only)
CREATE TABLE IF NOT EXISTS fp_earthquakes_quarantine (
  record_id text,
  run_id text,
  reject_reason text,
  raw_magnitude double precision,
  raw_depth_km double precision,
  raw_place text,
  rejected_at timestamp with time zone
);

-- 3. Tabel audit log eksekusi pipeline
CREATE TABLE IF NOT EXISTS fp_pipeline_audit (
  run_id text NOT NULL,
  window_start_utc timestamp with time zone NOT NULL,
  window_end_utc timestamp with time zone NOT NULL,
  raw_count integer,
  clean_count integer,
  rejected_count integer,
  execution_duration_sec double precision,
  status text,
  created_at timestamp with time zone,
  PRIMARY KEY (run_id)
);

-- 4. Tabel ringkasan harian
CREATE TABLE IF NOT EXISTS fp_summary_daily (
  event_date_utc date NOT NULL,
  total_events integer,
  avg_magnitude double precision,
  max_magnitude double precision,
  updated_at timestamp with time zone,
  PRIMARY KEY (event_date_utc)
);

-- 5. Tabel ringkasan berdasarkan kategori kedalaman
CREATE TABLE IF NOT EXISTS fp_summary_depth (
  depth_category text NOT NULL,
  total_events integer,
  avg_magnitude double precision,
  tsunami_count integer,
  updated_at timestamp with time zone,
  PRIMARY KEY (depth_category)
);

-- 6. Tabel ringkasan berdasarkan kategori magnitudo
CREATE TABLE IF NOT EXISTS fp_summary_magnitude (
  magnitude_category text NOT NULL,
  total_events integer,
  avg_magnitude double precision,
  max_magnitude double precision,
  updated_at timestamp with time zone,
  PRIMARY KEY (magnitude_category)
);

-- 7. Tabel ringkasan berdasarkan negara/wilayah
CREATE TABLE IF NOT EXISTS fp_summary_region (
  region_country text NOT NULL,
  total_events integer,
  avg_magnitude double precision,
  tsunami_count integer,
  updated_at timestamp with time zone,
  PRIMARY KEY (region_country)
);