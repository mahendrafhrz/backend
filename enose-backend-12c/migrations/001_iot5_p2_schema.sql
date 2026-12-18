-- ============================================================================
-- MIGRATION: IoT5 Platform P2 Gas Classification Full Schema
-- Version: 1.0
-- Date: 2026-12-16
-- ============================================================================
-- Sesuai dengan dokumen "DAFTAR KEBUTUHAN PLATFORM KELAS 5C"
-- ============================================================================

-- Drop old table if exists (backup first if needed!)
-- DROP TABLE IF EXISTS measurements CASCADE;

-- ============================================================================
-- a) TABLE: devices
-- ============================================================================
-- Menyimpan metadata perangkat dan status koneksi terakhir
CREATE TABLE IF NOT EXISTS devices (
    device_id VARCHAR(50) PRIMARY KEY,
    tenant VARCHAR(50) NOT NULL DEFAULT 'default',
    status_koneksi VARCHAR(20) NOT NULL DEFAULT 'offline',
    -- Values: 'online', 'offline_shutdown', 'offline_will'
    alasan_status VARCHAR(50) NOT NULL DEFAULT 'unknown',
    -- Values: 'boot', 'shutdown', 'will', 'unknown'
    fw_version_aktif VARCHAR(20),
    slot_aktif VARCHAR(10),
    -- Values: 'factory', 'ota_0', 'ota_1'
    last_seen TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_devices_tenant ON devices(tenant);
CREATE INDEX idx_devices_last_seen ON devices(last_seen DESC);

-- ============================================================================
-- b) TABLE: telemetry_inference (DATA UTAMA P2)
-- ============================================================================
-- Menyimpan hasil inferensi klasifikasi 6 gas
CREATE TABLE IF NOT EXISTS telemetry_inference (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(50) NOT NULL,
    msg_id VARCHAR(50) NOT NULL,
    ts_device TIMESTAMP WITH TIME ZONE NOT NULL,
    ts_server TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    ts_sync BOOLEAN NOT NULL DEFAULT false,
    uptime_ms BIGINT,
    fw_version VARCHAR(20),
    mode VARCHAR(10) NOT NULL,
    -- Values: 'live', 'replay'
    synthetic BOOLEAN NOT NULL DEFAULT false,
    schema_version VARCHAR(10) NOT NULL DEFAULT '1.0',
    model_id VARCHAR(50),
    model_sha256 VARCHAR(64),
    tugas VARCHAR(50) DEFAULT 'klasifikasi',
    label VARCHAR(50) NOT NULL,
    -- Nama gas: etanol, etilena, amonia, asetaldehida, aseton, toluena
    label_idx INTEGER NOT NULL,
    -- 0-5
    skor_json TEXT NOT NULL,
    -- JSON array [6 floats]
    nilai FLOAT,
    -- NULL untuk P2 klasifikasi
    nilai_satuan VARCHAR(20),
    -- NULL untuk P2
    latensi_inferensi_us INTEGER,
    sumber_cuplikan VARCHAR(100),
    -- Format: "D2:batch08:baris00000"
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT unique_device_msg UNIQUE(device_id, msg_id),
    CONSTRAINT check_label_idx CHECK (label_idx >= 0 AND label_idx <= 5),
    CONSTRAINT check_mode CHECK (mode IN ('live', 'replay'))
);

CREATE INDEX idx_telemetry_inference_device_ts ON telemetry_inference(device_id, ts_server DESC);
CREATE INDEX idx_telemetry_inference_ts_device ON telemetry_inference(ts_device DESC);
CREATE INDEX idx_telemetry_inference_mode ON telemetry_inference(mode);
CREATE INDEX idx_telemetry_inference_synthetic ON telemetry_inference(synthetic);
CREATE INDEX idx_telemetry_inference_label ON telemetry_inference(label);

-- ============================================================================
-- c) TABLE: telemetry_raw
-- ============================================================================
-- Menyimpan data sensor mentah (ADC, resistansi) - QoS 0 mode live
CREATE TABLE IF NOT EXISTS telemetry_raw (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(50) NOT NULL,
    msg_id VARCHAR(50) NOT NULL,
    ts_device TIMESTAMP WITH TIME ZONE NOT NULL,
    ts_server TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    ts_sync BOOLEAN NOT NULL DEFAULT false,
    mode VARCHAR(10) NOT NULL DEFAULT 'live',
    synthetic BOOLEAN NOT NULL DEFAULT false,
    kanal_json TEXT,
    -- JSON array channel names
    nilai_adc_json TEXT,
    -- JSON array ADC values
    resistansi_kohm_json TEXT,
    -- JSON array resistance in kOhm
    suhu_c FLOAT,
    kelembapan_rh FLOAT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT unique_raw_device_msg UNIQUE(device_id, msg_id)
);

CREATE INDEX idx_telemetry_raw_device_ts ON telemetry_raw(device_id, ts_server DESC);

-- ============================================================================
-- d) TABLE: telemetry_health
-- ============================================================================
-- Menyimpan health metrics perangkat - QoS 1
CREATE TABLE IF NOT EXISTS telemetry_health (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(50) NOT NULL,
    msg_id VARCHAR(50) NOT NULL,
    ts_server TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    heap_bebas_byte BIGINT,
    rssi_dbm INTEGER,
    reconnect_count INTEGER,
    publish_gagal_count INTEGER,
    reset_reason VARCHAR(100),
    slot_aktif VARCHAR(10),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT unique_health_device_msg UNIQUE(device_id, msg_id)
);

CREATE INDEX idx_telemetry_health_device_ts ON telemetry_health(device_id, ts_server DESC);

-- ============================================================================
-- e) TABLE: events_alarm (WAJIB!)
-- ============================================================================
-- Menyimpan event alarm dari perangkat - QoS 1
CREATE TABLE IF NOT EXISTS events_alarm (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(50) NOT NULL,
    msg_id VARCHAR(50) NOT NULL,
    ts_server TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    jenis VARCHAR(50) NOT NULL,
    -- alarm type: 'threshold_exceeded', 'sensor_error', etc.
    tingkat VARCHAR(20) NOT NULL,
    -- Values: 'info', 'peringatan', 'kritis'
    nilai_pemicu FLOAT,
    ambang FLOAT,
    pesan TEXT NOT NULL,
    -- Sanitized message
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT unique_alarm_device_msg UNIQUE(device_id, msg_id),
    CONSTRAINT check_tingkat CHECK (tingkat IN ('info', 'peringatan', 'kritis'))
);

CREATE INDEX idx_events_alarm_device_ts ON events_alarm(device_id, ts_server DESC);
CREATE INDEX idx_events_alarm_tingkat ON events_alarm(tingkat);

-- ============================================================================
-- f) TABLE: dead_letter (WAJIB!)
-- ============================================================================
-- Menyimpan pesan yang ditolak karena validation error
CREATE TABLE IF NOT EXISTS dead_letter (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ts_server TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    topik_asal VARCHAR(255) NOT NULL,
    alasan_tolak VARCHAR(50) NOT NULL,
    -- Values: 'json_tidak_sah', 'versi_tidak_dikenal', 'medan_hilang', 
    --         'id_tidak_cocok', 'terlalu_besar'
    versi_skema_diharapkan VARCHAR(10) NOT NULL DEFAULT '1.0',
    raw_payload TEXT NOT NULL,
    device_id_extracted VARCHAR(50),
    -- Extracted from topic if possible
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT check_alasan_tolak CHECK (
        alasan_tolak IN (
            'json_tidak_sah',
            'versi_tidak_dikenal',
            'medan_hilang',
            'id_tidak_cocok',
            'terlalu_besar'
        )
    )
);

CREATE INDEX idx_dead_letter_ts ON dead_letter(ts_server DESC);
CREATE INDEX idx_dead_letter_alasan ON dead_letter(alasan_tolak);
CREATE INDEX idx_dead_letter_device ON dead_letter(device_id_extracted);

-- ============================================================================
-- g) TABLE: ota_registry
-- ============================================================================
-- Menyimpan metadata firmware yang tersedia
CREATE TABLE IF NOT EXISTS ota_registry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fw_version VARCHAR(20) NOT NULL UNIQUE,
    fw_version_code INTEGER NOT NULL UNIQUE,
    fw_size_byte BIGINT NOT NULL,
    fw_sha256 VARCHAR(64) NOT NULL,
    fw_path TEXT NOT NULL,
    -- File path or S3 URL
    tanggal_unggah TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    catatan_perubahan TEXT,
    uploaded_by VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ota_registry_version ON ota_registry(fw_version);
CREATE INDEX idx_ota_registry_uploaded ON ota_registry(tanggal_unggah DESC);

-- ============================================================================
-- h) TABLE: ota_campaigns
-- ============================================================================
-- Menyimpan kampanye OTA per device dengan tracking 10 state
CREATE TABLE IF NOT EXISTS ota_campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_name VARCHAR(100) NOT NULL,
    fw_version VARCHAR(20) NOT NULL,
    device_id VARCHAR(50) NOT NULL,
    tenant VARCHAR(50) NOT NULL DEFAULT 'default',
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- Values: PENDING, OFFERED, DOWNLOADING, VERIFYING, FLASHING, 
    --         SUCCESS, FAILED, ROLLED_BACK, TIMEOUT, CANCELLED
    chunk_diterima INTEGER DEFAULT 0,
    chunk_total INTEGER,
    progress_percent FLOAT DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    last_state_change TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    durasi_state_ms BIGINT,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT check_ota_status CHECK (
        status IN (
            'PENDING',
            'OFFERED',
            'DOWNLOADING',
            'VERIFYING',
            'FLASHING',
            'SUCCESS',
            'FAILED',
            'ROLLED_BACK',
            'TIMEOUT',
            'CANCELLED'
        )
    )
);

CREATE INDEX idx_ota_campaigns_device ON ota_campaigns(device_id);
CREATE INDEX idx_ota_campaigns_status ON ota_campaigns(status);
CREATE INDEX idx_ota_campaigns_started ON ota_campaigns(started_at DESC);
CREATE INDEX idx_ota_campaigns_campaign ON ota_campaigns(campaign_name);

-- ============================================================================
-- i) TABLE: ota_state_history
-- ============================================================================
-- Menyimpan riwayat perubahan state OTA untuk analisis durasi per state
CREATE TABLE IF NOT EXISTS ota_state_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES ota_campaigns(id) ON DELETE CASCADE,
    device_id VARCHAR(50) NOT NULL,
    from_state VARCHAR(20),
    to_state VARCHAR(20) NOT NULL,
    duration_ms BIGINT,
    ts_change TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    chunk_progress INTEGER,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ota_state_history_campaign ON ota_state_history(campaign_id);
CREATE INDEX idx_ota_state_history_device ON ota_state_history(device_id);
CREATE INDEX idx_ota_state_history_ts ON ota_state_history(ts_change DESC);

-- ============================================================================
-- MIGRATION: Copy old measurements data to new schema (if exists)
-- ============================================================================
-- Only run if old 'measurements' table exists
DO $$
BEGIN
    IF EXISTS (SELECT FROM information_schema.tables 
               WHERE table_name = 'measurements') THEN
        
        -- Insert devices from old measurements
        INSERT INTO devices (device_id, fw_version_aktif, last_seen)
        SELECT DISTINCT 
            device_id,
            'v0.1.2' as fw_version_aktif,
            MAX(captured_at::timestamp with time zone) as last_seen
        FROM measurements
        WHERE device_id IS NOT NULL
        GROUP BY device_id
        ON CONFLICT (device_id) DO UPDATE
        SET last_seen = EXCLUDED.last_seen;
        
        -- Migrate measurements to telemetry_inference
        INSERT INTO telemetry_inference (
            device_id, msg_id, ts_device, ts_server,
            ts_sync, fw_version, mode, synthetic,
            label, label_idx, skor_json,
            latensi_inferensi_us, sumber_cuplikan
        )
        SELECT 
            COALESCE(device_id, 'Unknown') as device_id,
            id as msg_id,
            captured_at::timestamp with time zone as ts_device,
            created_at::timestamp with time zone as ts_server,
            true as ts_sync,
            'v0.1.2' as fw_version,
            'live' as mode,
            false as synthetic,
            COALESCE(predicted_class, 'Unknown') as label,
            CASE 
                WHEN predicted_class = 'Etanol' THEN 0
                WHEN predicted_class = 'Etilena' THEN 1
                WHEN predicted_class = 'Amonia' THEN 2
                WHEN predicted_class = 'Asetaldehida' THEN 3
                WHEN predicted_class = 'Aseton' THEN 4
                WHEN predicted_class = 'Toluena' THEN 5
                ELSE 0
            END as label_idx,
            COALESCE(features_json, '[]') as skor_json,
            NULL as latensi_inferensi_us,
            'migrated_from_measurements' as sumber_cuplikan
        FROM measurements
        ON CONFLICT (device_id, msg_id) DO NOTHING;
        
        RAISE NOTICE 'Migration completed: measurements -> telemetry_inference';
    ELSE
        RAISE NOTICE 'No old measurements table found, skipping migration';
    END IF;
END $$;

-- ============================================================================
-- VIEWS for backward compatibility and easier querying
-- ============================================================================

-- View: Latest device status
CREATE OR REPLACE VIEW v_device_status AS
SELECT 
    d.device_id,
    d.tenant,
    d.status_koneksi,
    d.alasan_status,
    d.fw_version_aktif,
    d.slot_aktif,
    d.last_seen,
    EXTRACT(EPOCH FROM (NOW() - d.last_seen)) as seconds_since_seen,
    COUNT(ti.id) as total_measurements
FROM devices d
LEFT JOIN telemetry_inference ti ON d.device_id = ti.device_id
GROUP BY d.device_id, d.tenant, d.status_koneksi, d.alasan_status, 
         d.fw_version_aktif, d.slot_aktif, d.last_seen;

-- View: Ingestion health metrics
CREATE OR REPLACE VIEW v_ingestion_health AS
SELECT 
    COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '1 hour') as received_last_hour,
    COUNT(DISTINCT device_id) as active_devices,
    COUNT(*) FILTER (WHERE mode = 'replay') as replay_count,
    COUNT(*) FILTER (WHERE mode = 'live') as live_count,
    COUNT(*) FILTER (WHERE synthetic = true) as synthetic_count,
    (SELECT COUNT(*) FROM dead_letter WHERE created_at > NOW() - INTERVAL '1 hour') as rejected_last_hour
FROM telemetry_inference;

-- View: OTA campaign summary
CREATE OR REPLACE VIEW v_ota_campaigns_summary AS
SELECT 
    campaign_name,
    fw_version,
    COUNT(*) as total_devices,
    COUNT(*) FILTER (WHERE status = 'SUCCESS') as success_count,
    COUNT(*) FILTER (WHERE status = 'FAILED') as failed_count,
    COUNT(*) FILTER (WHERE status = 'ROLLED_BACK') as rollback_count,
    COUNT(*) FILTER (WHERE status IN ('PENDING', 'OFFERED', 'DOWNLOADING', 'VERIFYING', 'FLASHING')) as in_progress_count,
    AVG(durasi_state_ms) FILTER (WHERE status = 'SUCCESS') as avg_duration_ms,
    MIN(started_at) as campaign_started,
    MAX(completed_at) as last_completed
FROM ota_campaigns
GROUP BY campaign_name, fw_version;

-- ============================================================================
-- GRANT permissions (adjust based on your user)
-- ============================================================================
-- GRANT ALL ON ALL TABLES IN SCHEMA public TO postgres;
-- GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- ============================================================================
-- END OF MIGRATION
-- ============================================================================
