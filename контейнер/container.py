class Container:
    def __init__(self):
        self._registrations = {}
        self._singletons = {}
        self._current_scope = None

    def register(self, name, factory, scope='transient'):
        self._registrations[name] = {
            'factory': factory,
            'scope': scope
        }

    def get(self, name):
        if name not in self._registrations:
            raise Exception(f'Не найдено: {name}')

        reg = self._registrations[name]
        scope = reg['scope']

        if scope == 'singleton':
            if name not in self._singletons:
                self._singletons[name] = reg['factory']()
            return self._singletons[name]

        if scope == 'transient':
            return reg['factory']()

        if scope == 'scoped':
            if self._current_scope is None:
                raise Exception('Нет активного скоупа')
            if name not in self._current_scope:
                self._current_scope[name] = reg['factory']()
            return self._current_scope[name]

    def begin_scope(self):
        self._current_scope = {}

    def end_scope(self):
        self._current_scope = None


# Пример использования
container = Container()

container.register('s', lambda: object(), 'singleton')
container.register('t', lambda: object(), 'transient')
container.register('c', lambda: object(), 'scoped')

# Singleton - один и тот же объект
s1 = container.get('s')
s2 = container.get('s')
print(s1 is s2)  # True

# Transient - разные объекты
t1 = container.get('t')
t2 = container.get('t')
print(t1 is t2)  # False

# Scoped - в рамках одного скоупа один объект
container.begin_scope()
c1 = container.get('c')
c2 = container.get('c')
print(c1 is c2)  # True
container.end_scope()
