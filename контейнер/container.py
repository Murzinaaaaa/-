from enum import Enum
from typing import Any, Callable, Optional

class Lifetime(Enum):
    SINGLETON = "singleton"
    SCOPED    = "scoped"
    TRANSIENT = "transient"

class Container:
    def __init__(self, parent: Optional["Container"] = None):
        self._parent = parent
        self._regs: dict[str, dict] = {}

    def register(self, name: str, factory: Callable[["Container"], Any],
                 lifetime: Lifetime = Lifetime.TRANSIENT) -> "Container":
        self._regs[name] = {"factory": factory, "lifetime": lifetime, "instance": None}
        return self

    def register_instance(self, name: str, instance: Any) -> "Container":
        return self.register(name, lambda c: instance, Lifetime.SINGLETON)

    def resolve(self, name: str) -> Any:
        reg = self._find(name)
        if not reg:
            raise KeyError(f"Сервис '{name}' не зарегистрирован")

        if reg["lifetime"] == Lifetime.SINGLETON:
            root = self._root()
            root_reg = root._find(name)
            if root_reg["instance"] is None:
                root_reg["instance"] = root_reg["factory"](root)
            return root_reg["instance"]

        if reg["lifetime"] == Lifetime.SCOPED:
            if reg["instance"] is None:
                reg["instance"] = reg["factory"](self)
            return reg["instance"]

        return reg["factory"](self)

    def begin_scope(self) -> "Container":
        child = Container(parent=self)
        for name, reg in self._regs.items():
            child._regs[name] = {**reg, "instance": None}
        return child

    def _find(self, name: str) -> Optional[dict]:
        if name in self._regs:
            return self._regs[name]
        return self._parent._find(name) if self._parent else None

    def _root(self) -> "Container":
        c = self
        while c._parent:
            c = c._parent
        return c

class Logger:
    def log(self, msg: str): print(f"[LOG] {msg}")

class UserRepository:
    def __init__(self):
        self.users = [{"id": 1, "name": "Анна"}, {"id": 2, "name": "Борис"}]
    def all(self): return self.users

class UserService:
    def __init__(self, repo: UserRepository, logger: Logger):
        self.repo, self.logger = repo, logger
    def list(self):
        self.logger.log("Запрошен список пользователей")
        return self.repo.all()

root = Container()
root.register("logger",    lambda c: Logger(),          Lifetime.SINGLETON)
root.register("userRepo",  lambda c: UserRepository(),  Lifetime.SINGLETON)
root.register("userService",
              lambda c: UserService(c.resolve("userRepo"), c.resolve("logger")),
              Lifetime.SCOPED)

print("=== Запрос 1 ===")
scope1 = root.begin_scope()
svc1 = scope1.resolve("userService")
print(svc1.list())
print("Singleton logger тот же?", scope1.resolve("logger") is root.resolve("logger"))

print("\n=== Запрос 2 (новый scope — userService другой) ===")
scope2 = root.begin_scope()
svc2 = scope2.resolve("userService")
print("userService тот же?", svc1 is svc2)
print("logger тот же?", scope2.resolve("logger") is scope1.resolve("logger"))
print(svc2.list())