CREATE TABLE IF NOT EXISTS sensor_events (
    event_id UUID PRIMARY KEY,
    event_ts TIMESTAMPTZ NOT NULL,
    equipment_id TEXT NOT NULL,
    type CHAR(1) NOT NULL,
    air_temperature_k NUMERIC(8,2) NOT NULL,
    process_temperature_k NUMERIC(8,2) NOT NULL,
    rotational_speed_rpm INTEGER NOT NULL,
    torque_nm NUMERIC(8,2) NOT NULL,
    tool_wear_min INTEGER NOT NULL,
    machine_failure SMALLINT NOT NULL,
    failure_type TEXT NOT NULL,
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    source TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
ALTER TABLE sensor_events REPLICA IDENTITY FULL;

