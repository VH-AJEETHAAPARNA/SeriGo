"""SQLite connection and schema initialization."""

import sqlite3
from pathlib import Path

# Columns added after the first release. Existing databases get them on startup.
_DELIVERY_MIGRATIONS = {
    "secondary_address_json": "TEXT",
    "secondary_consent": "INTEGER NOT NULL DEFAULT 0",
    "secondary_confirmed_on": "TEXT",
    "secondary_attempted": "INTEGER NOT NULL DEFAULT 0",
}


def connect(path: str | Path) -> sqlite3.Connection:
    database_path = Path(path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(connection: sqlite3.Connection) -> None:
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    connection.executescript(schema)
    existing = {row[1] for row in connection.execute("PRAGMA table_info(deliveries)")}
    for column, definition in _DELIVERY_MIGRATIONS.items():
        if column not in existing:
            connection.execute(f"ALTER TABLE deliveries ADD COLUMN {column} {definition}")
    connection.commit()
