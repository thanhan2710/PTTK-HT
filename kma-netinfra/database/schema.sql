-- KMA-NetInfra: lược đồ cơ sở dữ liệu SQLite (16 bảng)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    email         TEXT,
    role          TEXT NOT NULL CHECK (role IN ('ADMIN','ENGINEER','OPERATOR','LEADER','USER')),
    department    TEXT,
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
    created_at    TEXT NOT NULL,
    last_login    TEXT
);

CREATE TABLE IF NOT EXISTS locations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    building    TEXT,
    floor       TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS racks (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    code             TEXT NOT NULL UNIQUE,
    name             TEXT NOT NULL,
    location_id      INTEGER NOT NULL REFERENCES locations(id),
    u_height         INTEGER NOT NULL DEFAULT 42 CHECK (u_height > 0),
    power_capacity_w INTEGER NOT NULL DEFAULT 5000 CHECK (power_capacity_w >= 0),
    status           TEXT NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS devices (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    hostname      TEXT NOT NULL UNIQUE,
    asset_tag     TEXT NOT NULL UNIQUE,
    device_type   TEXT NOT NULL CHECK (device_type IN ('CORE_SWITCH','DISTRIBUTION_SWITCH','ACCESS_SWITCH','ROUTER','FIREWALL','WIRELESS_CONTROLLER','ACCESS_POINT','SERVER','LOAD_BALANCER')),
    vendor        TEXT,
    model         TEXT,
    serial_number TEXT,
    management_ip TEXT NOT NULL UNIQUE,
    mac_address   TEXT,
    os_version    TEXT,
    rack_id       INTEGER REFERENCES racks(id),
    u_position    INTEGER,
    status        TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','down','maintenance','retired')),
    critical_level TEXT NOT NULL DEFAULT 'MEDIUM' CHECK (critical_level IN ('LOW','MEDIUM','HIGH','CRITICAL')),
    simulated     INTEGER NOT NULL DEFAULT 1 CHECK (simulated IN (0,1)),
    notes         TEXT,
    created_at    TEXT NOT NULL,
    updated_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS vlans (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    vlan_number INTEGER NOT NULL UNIQUE CHECK (vlan_number BETWEEN 1 AND 4094),
    name        TEXT NOT NULL,
    department  TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS interfaces (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id   INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    speed_mbps  INTEGER,
    mac_address TEXT,
    ip_address  TEXT,
    vlan_id     INTEGER REFERENCES vlans(id),
    admin_status TEXT NOT NULL DEFAULT 'up' CHECK (admin_status IN ('up','down')),
    oper_status  TEXT NOT NULL DEFAULT 'up' CHECK (oper_status IN ('up','down')),
    description TEXT,
    UNIQUE (device_id, name)
);

CREATE TABLE IF NOT EXISTS network_links (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    source_device_id INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    source_interface TEXT,
    target_device_id INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    target_interface TEXT,
    link_type        TEXT NOT NULL CHECK (link_type IN ('FIBER','COPPER','WIRELESS','LOGICAL')),
    bandwidth_mbps   INTEGER NOT NULL DEFAULT 1000 CHECK (bandwidth_mbps > 0),
    status           TEXT NOT NULL DEFAULT 'up' CHECK (status IN ('up','down','degraded')),
    CHECK (source_device_id <> target_device_id)
);

CREATE TABLE IF NOT EXISTS subnets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cidr        TEXT NOT NULL UNIQUE,
    gateway     TEXT,
    vlan_id     INTEGER NOT NULL REFERENCES vlans(id),
    location_id INTEGER REFERENCES locations(id),
    description TEXT
);

CREATE TABLE IF NOT EXISTS ip_addresses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ip_address  TEXT NOT NULL UNIQUE,
    subnet_id   INTEGER NOT NULL REFERENCES subnets(id) ON DELETE CASCADE,
    device_id   INTEGER REFERENCES devices(id) ON DELETE SET NULL,
    mac_address TEXT,
    hostname    TEXT,
    status      TEXT NOT NULL DEFAULT 'free' CHECK (status IN ('free','allocated','reserved')),
    assigned_to TEXT,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS monitoring_metrics (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id          INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    cpu_pct            REAL,
    memory_pct         REAL,
    latency_ms         REAL,
    packet_loss_pct    REAL,
    bandwidth_in_mbps  REAL,
    bandwidth_out_mbps REAL,
    status             TEXT NOT NULL DEFAULT 'up',
    collected_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS alert_rules (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    metric_type     TEXT NOT NULL CHECK (metric_type IN ('cpu_pct','memory_pct','latency_ms','packet_loss_pct','device_down')),
    operator        TEXT NOT NULL CHECK (operator IN ('>','>=','<','<=','==')),
    threshold_value REAL NOT NULL,
    severity        TEXT NOT NULL CHECK (severity IN ('INFO','WARNING','CRITICAL')),
    is_enabled      INTEGER NOT NULL DEFAULT 1 CHECK (is_enabled IN (0,1)),
    description     TEXT
);

CREATE TABLE IF NOT EXISTS alerts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id       INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    rule_id         INTEGER REFERENCES alert_rules(id) ON DELETE SET NULL,
    severity        TEXT NOT NULL CHECK (severity IN ('INFO','WARNING','CRITICAL')),
    title           TEXT NOT NULL,
    message         TEXT,
    metric_value    REAL,
    status          TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','acknowledged','resolved')),
    acknowledged_by INTEGER REFERENCES users(id),
    created_at      TEXT NOT NULL,
    resolved_at     TEXT
);

CREATE TABLE IF NOT EXISTS incident_tickets (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_code      TEXT NOT NULL UNIQUE,
    title            TEXT NOT NULL,
    description      TEXT,
    priority         TEXT NOT NULL CHECK (priority IN ('LOW','MEDIUM','HIGH','URGENT')),
    status           TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','assigned','in_progress','resolved','closed')),
    device_id        INTEGER REFERENCES devices(id) ON DELETE SET NULL,
    alert_id         INTEGER REFERENCES alerts(id) ON DELETE SET NULL,
    reporter_id      INTEGER NOT NULL REFERENCES users(id),
    assignee_id      INTEGER REFERENCES users(id),
    resolution_notes TEXT,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL,
    resolved_at      TEXT
);

CREATE TABLE IF NOT EXISTS maintenance_schedules (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    device_id       INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    technician_id   INTEGER NOT NULL REFERENCES users(id),
    scheduled_start TEXT NOT NULL,
    scheduled_end   TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'planned' CHECK (status IN ('planned','in_progress','completed','cancelled')),
    notes           TEXT,
    created_at      TEXT NOT NULL,
    CHECK (scheduled_end > scheduled_start)
);

CREATE TABLE IF NOT EXISTS config_backups (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id       INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    version_tag     TEXT NOT NULL,
    config_content  TEXT NOT NULL,
    checksum_sha256 TEXT NOT NULL,
    created_by      INTEGER NOT NULL REFERENCES users(id),
    notes           TEXT,
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER,
    username    TEXT,
    action      TEXT NOT NULL,
    entity_type TEXT,
    entity_id   TEXT,
    details     TEXT,
    ip_address  TEXT,
    created_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_devices_type        ON devices(device_type);
CREATE INDEX IF NOT EXISTS idx_devices_status      ON devices(status);
CREATE INDEX IF NOT EXISTS idx_interfaces_device   ON interfaces(device_id);
CREATE INDEX IF NOT EXISTS idx_links_source        ON network_links(source_device_id);
CREATE INDEX IF NOT EXISTS idx_links_target        ON network_links(target_device_id);
CREATE INDEX IF NOT EXISTS idx_ip_subnet           ON ip_addresses(subnet_id);
CREATE INDEX IF NOT EXISTS idx_ip_status           ON ip_addresses(status);
CREATE INDEX IF NOT EXISTS idx_metrics_dev_time    ON monitoring_metrics(device_id, collected_at);
CREATE INDEX IF NOT EXISTS idx_alerts_status       ON alerts(status, severity);
CREATE INDEX IF NOT EXISTS idx_alerts_device_rule  ON alerts(device_id, rule_id);
CREATE INDEX IF NOT EXISTS idx_incidents_status    ON incident_tickets(status);
CREATE INDEX IF NOT EXISTS idx_maint_device        ON maintenance_schedules(device_id, scheduled_start);
CREATE INDEX IF NOT EXISTS idx_backups_device      ON config_backups(device_id, created_at);
CREATE INDEX IF NOT EXISTS idx_audit_created       ON audit_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_audit_user          ON audit_logs(username, action);
