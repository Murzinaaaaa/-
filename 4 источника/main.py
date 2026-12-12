import sqlite3
import threading
import time
import random
import json

# НАСТРОЙКИ ИСТОЧНИКОВ
SOURCES = [
    {"id": 1, "name": "Источник 1", "type": "int", "min": 0, "max": 1000, "objects": 1000},
    {"id": 2, "name": "Источник 2", "type": "float", "min": 0, "max": 1000, "objects": 1000},
    {"id": 3, "name": "Источник 3", "type": "bool", "min": 0, "max": 1, "objects": 1000},
    {"id": 4, "name": "Источник 4", "type": "int", "min": 0, "max": 1000, "objects": 1000}
]

# Создаём базу
def init_db():
    conn = sqlite3.connect("data.db")
    conn.execute("PRAGMA journal_mode=WAL")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source INTEGER,
            object_id INTEGER,
            value TEXT,
            value_type TEXT,
            timestamp REAL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source INTEGER,
            count INTEGER,
            timestamp REAL
        )
    """)
    conn.commit()
    conn.close()
    print("База создана, WAL включён", flush=True)

# Генерируем значение
def generate_value(cfg):
    t = cfg["type"]
    if t == "int":
        return random.randint(cfg["min"], cfg["max"])
    elif t == "float":
        return round(random.uniform(cfg["min"], cfg["max"]), 2)
    elif t == "bool":
        return random.choice([True, False])

# Источник данных
def data_source(cfg):
    source_id = cfg["id"]
    conn = sqlite3.connect("data.db")
    conn.execute("PRAGMA journal_mode=WAL")

    while True:
        count = random.randint(100, 600)
        values = []

        for j in range(count):
            object_id = random.randint(1, cfg["objects"])
            value = generate_value(cfg)
            values.append((source_id, object_id, str(value), cfg["type"], time.time()))

        conn.executemany(
            "INSERT INTO readings (source, object_id, value, value_type, timestamp) VALUES (?, ?, ?, ?, ?)",
            values
        )
        conn.commit()

        json_file = f"source_{source_id}_data.json"
        with open(json_file, "a", encoding="utf-8") as f:
            for v in values:
                line = {"object_id": v[1], "value": v[2], "time": v[4]}
                f.write(json.dumps(line) + "\n")

        print(f"{cfg['name']} записал {count} значений", flush=True)
        time.sleep(1)

def reader():
    while True:
        conn = sqlite3.connect("data.db")
        cursor = conn.cursor()
        now = time.time()

        print("\n===== ТРЕНДЫ (последние 2 секунды) =====", flush=True)
        for cfg in SOURCES:
            source_id = cfg["id"]
            cursor.execute(
                "SELECT COUNT(*) FROM readings WHERE source=? AND timestamp>?",
                (source_id, now - 2)
            )
            count = cursor.fetchone()[0]

            cursor.execute(
                "INSERT INTO trends (source, count, timestamp) VALUES (?, ?, ?)",
                (source_id, count, now)
            )

            bar = "#" * (count // 10)
            print(f"{cfg['name']} ({cfg['type']}): {count:4d} записей | {bar}", flush=True)

        conn.commit()
        conn.close()
        print("=========================================\n", flush=True)
        time.sleep(2)

init_db()

# Запускаем 4 источника
for cfg in SOURCES:
    t = threading.Thread(target=data_source, args=(cfg,))
    t.start()

t_reader = threading.Thread(target=reader)
t_reader.start()

while True:
    time.sleep(1)
