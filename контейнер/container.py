import json
import os
import sqlite3


class MemoryStorage:
    """Хранение в оперативной памяти."""

    def __init__(self):
        self.data = {}

    def save(self, name, obj):
        self.data[name] = obj

    def get(self, name):
        return self.data.get(name)

class JsonStorage:
    """Хранение в JSON-файле."""

    def __init__(self, path="storage.json"):
        self.path = path
        if not os.path.exists(path):
            self._write({})

    def _read(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save(self, name, obj):
        data = self._read()
        data[name] = obj
        self._write(data)

    def get(self, name):
        return self._read().get(name)


class SqliteStorage:
    """Хранение в базе данных SQLite."""

    def __init__(self, path="storage.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS objects (name TEXT PRIMARY KEY, value TEXT)"
        )
        self.conn.commit()

    def save(self, name, obj):
        self.conn.execute(
            "INSERT OR REPLACE INTO objects (name, value) VALUES (?, ?)",
            (name, json.dumps(obj, ensure_ascii=False)),
        )
        self.conn.commit()

    def get(self, name):
        row = self.conn.execute(
            "SELECT value FROM objects WHERE name = ?", (name,)
        ).fetchone()
        return json.loads(row[0]) if row else None

    def close(self):
        self.conn.close()


class Container:
    """Контейнер: одинаково работает с любым вариантом хранения."""

    def __init__(self, storage):
        self.storage = storage

    def save(self, name, obj):
        self.storage.save(name, obj)

    def get(self, name):
        return self.storage.get(name)


def create_container(kind, **kwargs):
    """Создаёт контейнер: 'memory', 'json' или 'sqlite'."""
    variants = {
        "memory": MemoryStorage,
        "json": JsonStorage,
        "sqlite": SqliteStorage,
    }
    if kind not in variants:
        raise ValueError(f"Неизвестный тип хранения: {kind}")
    return Container(variants[kind](**kwargs))


if __name__ == "__main__":
    for kind in ("memory", "json", "sqlite"):
        container = create_container(kind)
        container.save("user1", {"name": "Анна", "age": 25})
        container.save("settings", {"theme": "dark"})

        print(kind, container.get("user1"))     # {'name': 'Анна', 'age': 25}
        print(kind, container.get("settings"))  # {'theme': 'dark'}
        print(kind, container.get("unknown"))   # None