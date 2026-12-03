# Milestone 3 - Smart Ship Repair System
# Data Structure: Stack
# Algorithm Strategy: Greedy

# Creates a class to manage the player's repair system
class RepairSystem:

    # Runs automatically when a RepairSystem object is created
    def __init__(self):

        # List of repair kits and how much health each restores
        self.kits = [10, 20, 40]

        # Empty stack used to store previous repair states
        self.history = []

    # Saves the player's health and repair kits before repairing
    def save_state(self, health):

        # Pushes the current health and a copy of the kits onto the stack
        self.history.append((health, self.kits.copy()))

    # Reverses the player's most recent repair
    def undo_repair(self, health):

        # Checks if the stack is empty
        if not self.history:

            # Returns the current health because there is nothing to undo
            return health

        # Removes the most recent saved state from the stack
        old_health, old_kits = self.history.pop()

        # Restores the player's previous repair kits
        self.kits = old_kits

        # Returns the player's previous health
        return old_health


    
    # Chooses the best available repair kit using a greedy algorithm
    def choose_kit(self, health):

        # Calculates how much health the player is missing
        missing_health = 100 - health

        # Checks if the player already has full health
        if missing_health <= 0:

            # Returns None because no repair is needed
            return None

        # Stores the best repair kit found so far
        best_kit = None

        # Stores the highest amount of effective healing found
        best_healing = 0

        # Loops through each available repair kit
        for kit in self.kits:

            # Calculates how much health the kit can actually restore
            healing = min(kit, missing_health)

            # Checks if this kit provides more healing
            if healing > best_healing:

                # Updates the best repair kit
                best_kit = kit

                # Updates the highest healing amount
                best_healing = healing

            # Checks if this kit provides the same amount of healing
            elif healing == best_healing:

                # Prefers the smaller kit to avoid wasting resources
                if best_kit is None or kit < best_kit:

                    # Updates the best kit to the smaller kit
                    best_kit = kit

        # Returns the best available repair kit
        return best_kit


    # Repairs the player's health using the best available kit
    def smart_repair(self, health):

        # Calls the greedy algorithm to choose the best kit
        kit = self.choose_kit(health)

        # Checks if no suitable repair kit was found
        if kit is None:

            # Returns the current health without changing anything
            return health

        # Saves the current health and inventory onto the stack
        self.save_state(health)

        # Removes the used repair kit from the inventory
        self.kits.remove(kit)

        # Restores health without allowing it to exceed 100
        return min(100, health + kit)

        # Clears the repair history when the player's turn ends
    def clear_history(self):

        # Removes all saved states from the stack
        self.history.clear()
