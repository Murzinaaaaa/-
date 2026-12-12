class Character:
    def __init__(self, name, hp, mana, damage):
        if hp < 0 or mana < 0 or damage <= 0:
            raise ValueError("Неверные значения")
        self.name = name
        self._hp = hp
        self._mana = mana
        self.damage = damage
# методы
    def get_hp(self):
        return self._hp

    def get_mana(self):
        return self._mana

    def take_damage(self, amount):
        self._hp -= amount
        if self._hp < 0:
            self._hp = 0

    def is_alive(self):
        return self._hp > 0

    def attack(self, target):
        target.take_damage(self.damage)
        print(f"{self.name} атакует {target.name} (-{self.damage} HP)")

    def use_ability(self, target):
        pass


class Elf(Character):
    def __init__(self, name):
        super().__init__(name, 80, 40, 15)

    def use_ability(self, target):
        self._mana -= 15
        target.take_damage(30)
        print(f"{self.name} точный выстрел в {target.name} (-30 HP)")


class Demon(Character):
    def __init__(self, name):
        super().__init__(name, 100, 50, 20)

    def use_ability(self, target):
        self._mana -= 25
        target.take_damage(40)
        print(f"{self.name} огненный шар в {target.name} (-40 HP)")


class Angel(Character):
    def __init__(self, name):
        super().__init__(name, 90, 60, 12)

    def use_ability(self, target):
        self._mana -= 20
        target.take_damage(37)
        print(f"{self.name} свет в {target.name} (-37 HP)")


class Troll(Character):
    def __init__(self, name):
        super().__init__(name, 140, 20, 18)

    def use_ability(self, target):
        self._mana -= 10
        self._hp += 30
        target.take_damage(28)
        print(f"{self.name} реген + удар {target.name} (-28 HP)")


fighters = [Elf("Эльф"), Demon("Демон"), Angel("Ангел"), Troll("Тролль")]

round_num = 1
# жив
while True:
    alive = []
    for f in fighters:
        if f.is_alive():
            alive.append(f)

    if len(alive) <= 1:
        break

    print(f"\n--- Раунд {round_num} ---")
    for fighter in alive:
        target = None
        for f in alive:
            if f != fighter:
                target = f
                break
# проверка
        if target is None:
            break

        if fighter.get_mana() >= 15:
            fighter.use_ability(target)
        else:
            fighter.attack(target)

    round_num += 1
# победа
winner = None
for f in fighters:
    if f.is_alive():
        winner = f
        break

if winner:
    print(f"\nПобедил: {winner.name}")
else:
    print("\nВсе погибли")
