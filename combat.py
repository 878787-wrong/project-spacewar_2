
# Spacewar - Combat System
# Handles weapons, damage, energy, and shields

WEAPONS = {
    "laser": {"damage": 10, "energy": 5},
    "missile": {"damage": 20, "energy": 15},
    "plasma": {"damage": 30, "energy": 25}
}


class CombatSystem:
    def __init__(self):
        self.energy = 100
        self.shield = 50

    def attack(self, weapon, enemy_health):
        if weapon not in WEAPONS:
            return enemy_health, "Invalid weapon"

        damage = WEAPONS[weapon]["damage"]
        cost = WEAPONS[weapon]["energy"]

        if self.energy < cost:
            return enemy_health, "Not enough energy"

        self.energy -= cost
        enemy_health = max(0, enemy_health - damage)

        return enemy_health, f"{weapon} dealt {damage} damage"

    def recharge(self):
        self.energy = min(100, self.energy + 20)
        return self.energy

    def defend(self, damage):
        blocked = min(self.shield, damage)
        self.shield -= blocked
        return damage - blocked


    def greedy_attack(self, enemy_health):
        """Choose the weapon with the best damage-to-energy ratio."""
        affordable = [
            weapon for weapon in WEAPONS
            if WEAPONS[weapon]["energy"] <= self.energy
        ]

        if not affordable:
            return enemy_health, "Not enough energy", None

        best_weapon = max(
            affordable,
            key=lambda weapon: (
                WEAPONS[weapon]["damage"] / WEAPONS[weapon]["energy"]
            )
        )

        new_health, result = self.attack(best_weapon, enemy_health)

        return new_health, result, best_weapon
