import sqlite3
import threading
import time
import random
import json

SOURCES = [
    {"id": 1, "name": "Источник 1", "type": "int", "min": 0, "max": 1000, "objects": 1000},
    {"id": 2, "name": "Источник 2", "type": "float", "min": 0, "max": 1000, "objects": 1000},
    {"id": 3, "name": "Источник 3", "type": "bool", "min": 0, "max": 1, "objects": 1000},
    {"id": 4, "name": "Источник 4", "type": "int", "min": 0, "max": 1000, "objects": 1000}
]

def init_db():
    conn = sqlite3.connect("data.db")
    conn.execute("PRAGMA journal_mode=WAL")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS readings (id INTEGER PRIMARY KEY AUTOINCREMENT, source INTEGER, object_id INTEGER, value TEXT, value_type TEXT, timestamp REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS trends (id INTEGER PRIMARY KEY AUTOINCREMENT, source INTEGER, count INTEGER, timestamp REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS errors (id INTEGER PRIMARY KEY AUTOINCREMENT, source INTEGER, object_id INTEGER, value TEXT, expected_type TEXT, timestamp REAL)")
    conn.commit()
    conn.close()

def validate(value, expected_type):
    if expected_type == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    elif expected_type == "float":
        return isinstance(value, float)
    elif expected_type == "bool":
        return isinstance(value, bool)
    return False

def log_error(source_id, object_id, value, expected_type):
    conn = sqlite3.connect("data.db", timeout=30)
    conn.execute("INSERT INTO errors (source, object_id, value, expected_type, timestamp) VALUES (?, ?, ?, ?, ?)",
                 (source_id, object_id, str(value), expected_type, time.time()))
    conn.commit()
    conn.close()

def generate_value(cfg):
    t = cfg["type"]
    if t == "int":
        return random.randint(cfg["min"], cfg["max"])
    elif t == "float":
        return round(random.uniform(cfg["min"], cfg["max"]), 2)
    elif t == "bool":
        return random.choice([True, False])

def data_source(cfg):
    source_id = cfg["id"]
    conn = sqlite3.connect("data.db", timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    json_file = f"source_{source_id}_data.json"

    while True:
        count = random.randint(100, 600)
        values = []
        for j in range(count):
            object_id = random.randint(1, cfg["objects"])
            value = generate_value(cfg)
            if not validate(value, cfg["type"]):
                log_error(source_id, object_id, value, cfg["type"])
                continue
            values.append((source_id, object_id, str(value), cfg["type"], time.time()))

        with open(json_file, "w", encoding="utf-8") as f:
            for v in values:
                f.write(json.dumps({"object_id": v[1], "value": v[2], "time": v[4]}) + "\n")
            f.flush()

        if values:
            conn.executemany(
                "INSERT INTO readings (source, object_id, value, value_type, timestamp) VALUES (?, ?, ?, ?, ?)",
                values
            )
            conn.commit()

        open(json_file, "w").close()

        print(f"{cfg['name']}: {len(values)} записей → БД, журнал очищен", flush=True)
        time.sleep(1)

def reader():
    while True:
        conn = sqlite3.connect("data.db", timeout=30)
        c = conn.cursor()
        now = time.time()
        print("\n===== ТРЕНДЫ =====", flush=True)
        for cfg in SOURCES:
            c.execute("SELECT COUNT(*) FROM readings WHERE source=? AND timestamp>?", (cfg["id"], now - 2))
            count = c.fetchone()[0]
            c.execute("INSERT INTO trends (source, count, timestamp) VALUES (?, ?, ?)", (cfg["id"], count, now))
            print(f"{cfg['name']}: {count} записей | {'#' * (count // 10)}", flush=True)
        conn.commit()
        conn.close()
        time.sleep(2)

init_db()
for cfg in SOURCES:
    threading.Thread(target=data_source, args=(cfg,), daemon=True).start()
threading.Thread(target=reader, daemon=True).start()
while True:
    time.sleep(1)
