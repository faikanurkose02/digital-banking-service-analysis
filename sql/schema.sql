PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS customer (
  customer_id TEXT PRIMARY KEY, display_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_request (
  request_id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id TEXT NOT NULL REFERENCES customer(customer_id),
  category TEXT NOT NULL CHECK(category IN ('statement','profile','card_delivery','general')),
  description TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'OPEN' CHECK(status IN ('OPEN','IN_PROGRESS','RESOLVED','CANCELLED')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS request_event (
  event_id INTEGER PRIMARY KEY AUTOINCREMENT,
  request_id INTEGER NOT NULL REFERENCES service_request(request_id),
  actor TEXT NOT NULL, old_status TEXT, new_status TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '', occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_request_customer_status ON service_request(customer_id,status);
INSERT OR IGNORE INTO customer VALUES ('C001','Demo Customer A'),('C002','Demo Customer B');
