# ==========================================
# Aishwarya - Players/Actions (Milestone 2)
# ==========================================
#
# What this file does (the big picture):
# - Keeps track of the player (name, health, oil, location)
# - Shows a menu so the player can pick what to do
# - Lets the player save their game to a file and load it back later
# - Lets you start the game with options typed in the terminal
#
# ------------------------------------------
# IMPORTS
# An "import" lets us use code that someone else already wrote.
# ------------------------------------------
import argparse  # reads options typed in the terminal (like --name Nova)
import json      # saves/loads data in a text format called JSON
import os        # lets us check things about files (like "does it exist?")


# ==========================================
# OOP (Object-Oriented Programming): the Player class
# ==========================================
# A CLASS is a blueprint. It describes what a "Player" is:
#   - the DATA it holds (name, health, oil, location)  -> called attributes
#   - the THINGS it can do (inspect, repair, ...)      -> called methods
#
# Before, we stored the player in a dictionary and had separate functions.
# Now the data and the actions live together in one tidy package.
#
# Using the blueprint to make a real player is called making an "object":
#     hero = Player("Nova")
# Now "hero" is one Player object. You could make many players if you wanted.
class Player:

    # __init__ runs automatically the moment you create a new Player.
    # Its job is to set up the starting values.
    #
    # "self" means "this specific player I'm working on".
    # Every method in a class must have "self" as its first parameter.
    #
    # health=100, oil=5, location="Earth" are DEFAULT values:
    # if you don't give a value, Python uses these.
    # "name" has no default, so you MUST give it one.
    def __init__(self, name, health=100, oil=5, location="Earth"):
        # "self.name = name" means: store the name inside this player.
        # These stored values are the player's "state" (its current info).
        self.name = name
        self.health = health
        self.oil = oil
        self.location = location

    # A METHOD is a function that belongs to a class.
    # This one prints out everything about the player.
    # We use "self.name" (not just "name") to get this player's own data.
    def inspect(self):
        print("Player:", self.name)
        print("Health:", self.health)
        print("Oil:", self.oil)
        print("Location:", self.location)

    # This method CHANGES the player's state: it heals the ship.
    def repair(self):
        # Add 10 to the current health
        self.health = self.health + 10

        # Health should never go above 100, so if it does, set it back.
        if self.health > 100:
            self.health = 100

        print("You repaired the ship. Health:", self.health)

    # Turns the Player object into a regular dictionary.
    # Why? The JSON file format can only store simple things like
    # dictionaries, lists, text and numbers. It does NOT know what a
    # "Player" is. So we convert it to a dictionary before saving.
    def to_dict(self):
        return {
            "name": self.name,
            "health": self.health,
            "oil": self.oil,
            "location": self.location,
        }


# ==========================================
# File I/O (Input/Output): saving and loading
# ==========================================
# "File I/O" just means reading from and writing to files on the computer.
# This is how the game remembers your progress after you close it.

# Saves the player to a file.
#   player   = the Player object to save
#   filename = the name of the file, like "save.json"
def save_game(player, filename):
    # open(filename, "w") opens the file for WRITING ("w").
    # If the file doesn't exist, Python creates it.
    # If it does exist, it gets replaced with the new save.
    #
    # "with ... as f" is the safe way to open files: Python automatically
    # closes the file for us when the indented block is finished.
    with open(filename, "w") as f:
        # json.dump writes the dictionary into the file as JSON text.
        # We use to_dict() first because JSON can't store a Player directly.
        json.dump(player.to_dict(), f)
    print("Game saved.")


# Loads a player from a file.
# Gives back a Player object, or None if there is no save file.
def load_game(filename):
    # os.path.exists checks if the file is really there.
    # If it's not (like the very first time you play), there is nothing
    # to load, so we return None, which means "nothing".
    if not os.path.exists(filename):
        return None

    # open(filename) with no second part opens the file for READING.
    with open(filename) as f:
        # json.load reads the JSON text and turns it back into a dictionary.
        data = json.load(f)

    # Now we rebuild a Player object from the saved dictionary.
    # This is the reverse of to_dict().
    return Player(data["name"], data["health"], data["oil"], data["location"])


# ==========================================
# Recursion: a function that calls itself
# ==========================================
# Recursion is when a function calls ITSELF to solve a smaller piece of
# the same problem.
#
# Here: we ask for a choice. If the answer is good, we're done.
# If it's bad, we just call ask_choice() again, which asks again.
# It keeps repeating until the player finally types something valid.
def ask_choice():
    choice = input("Enter your choice (1-6): ")

    # BASE CASE: the situation where the function stops calling itself.
    # Every recursive function NEEDS one, or it would repeat forever.
    # Here, the base case is "the choice is valid", so we return it.
    if choice in ["1", "2", "3", "4", "5", "6"]:
        return choice

    # RECURSIVE CASE: the choice was bad, so print a message and
    # call this same function again to ask one more time.
    print("Invalid choice, try again.")
    return ask_choice()  # <-- the function calls itself


# ==========================================
# Interface: the TUI menu
# ==========================================
# TUI = "Text User Interface". It's a menu made out of text that shows
# up in the terminal, instead of buttons in a window.

# A list of the menu options. The order here is the order they appear.
actions = ["Explore", "Attack", "Repair", "Inspect Ship", "Save", "Quit"]


# Draws the menu and returns the option the player picked.
def show_menu(player):
    # "\n" means "start a new line", which adds a blank line for spacing.
    print("\n==============================")

    # A status bar so the player can always see their health and oil.
    print(player.name, "| Health:", player.health, "| Oil:", player.oil)
    print("==============================")

    # Print each action with a number in front of it.
    # range(len(actions)) gives 0, 1, 2, ... up to the last position.
    # We print i + 1 because people count from 1, but Python counts from 0.
    # str(...) turns the number into text so we can put "." after it.
    for i in range(len(actions)):
        print(str(i + 1) + ".", actions[i])

    # Ask the player to choose (this uses the recursive function above)
    # and hand their choice back to whoever called show_menu.
    return ask_choice()


# ==========================================
# Main game loop: where everything comes together
# ==========================================
def main():

    # ------------------------------------------
    # Command-line arguments (argparse)
    # ------------------------------------------
    # These are options typed in the terminal when you start the program.
    # Example:
    #     python players.py --name Nova --file nova.json
    #
    # That way you can change the player's name or save file
    # without editing the code.

    # Make a "parser", which is the thing that reads the options.
    parser = argparse.ArgumentParser()

    # Add an option called --name. If you don't type it, it's "Player".
    parser.add_argument("--name", default="Player")

    # Add an option called --file (the save file). Default is "save.json".
    parser.add_argument("--file", default="save.json")

    # Read what was typed. The results are stored in "args", so you get
    # them with args.name and args.file.
    args = parser.parse_args()

    # ------------------------------------------
    # Start the game: resume a save, or make a new player
    # ------------------------------------------
    player = load_game(args.file)   # try to load a saved game first
    if player is None:              # None means there was no save file
        player = Player(args.name)  # so make a brand new player instead

    # ------------------------------------------
    # The loop that keeps the game running
    # ------------------------------------------
    # "playing" is a True/False switch. The loop repeats while it's True.
    # When the player picks Quit, we flip it to False and the loop ends.
   # Kadir - Enemy Health System
# The enemy starts with 100 health.
    enemy_health = 100 
    playing = True
    while playing:

        # Show the menu and get the player's choice.
        # Choices are text ("1", "2", ...), not numbers, so we compare
        # them to text in quotes.
        choice = show_menu(player)

        if choice == "1":
            print("You chose to explore.")   # teammate fills this in later
        elif choice == "2":
            # Kadir - Player Attack Action
         print("You chose to attack!")   
         attack_choice = input("Choose attack (1 = Laser, 2 = Missile): ") # teammate fills this in later
         if attack_choice == "1":
           # Missile reduces enemy health by 20.E
            enemy_health = max(0, enemy_health - 10)
            print("Laser fired! You dealt 10 damage.")
            print("Enemy health:", enemy_health)
         elif attack_choice == "2":
             # Missile reduces enemy health by 20.
            enemy_health = max(0, enemy_health - 20)
            print("Missile launched! You dealt 20 damage.")
            print("Enemy health:", enemy_health)
         else:
            print("Invalid attack choice.")
        elif choice == "3":
            player.repair()                  # calls the Player method
        elif choice == "4":
            player.inspect()                 # calls the Player method
        elif choice == "5":
            save_game(player, args.file)     # writes the save file
        elif choice == "6":
            playing = False                  # ends the loop, game over


# This line means: "only start the game if THIS file was run directly."
# If a teammate imports this file into theirs, the game won't
# start by accident. It only runs when you do: python players.py
if __name__ == "__main__":
    main()
'''

# ==========================================
# Second Person - Exploration/Location
# ==========================================

# Planning
# The player can choose a location to explore.
# Locations are stored in a list.
# The player chooses a location and their current
# location is updated.


# Locations
locations = [
    "Earth",
    "Mars",
    "Asteroid Belt",
    "Space Station"
]


# Expolartion Functions
def explore(player):
    print("\n--- Available Locations ---")

    for i in range(len(locations)):
        print(str(i + 1) + ". " + locations[i])

    choice = input("Choose a location: ")

    if choice == "1":
        player["location"] = locations[0]
    elif choice == "2":
        player["location"] = locations[1]
    elif choice == "3":
        player["location"] = locations[2]
    elif choice == "4":
        player["location"] = locations[3]
    else:
        print("Invalid location.")

    print("Current location:", player["location"])





'''

'''

# ==========================================
# Third Person - Encounters/Enemies
# ==========================================

# Planning
# The player can encounter an enemy.
# The player chooses whether to fight or escape.
# The choice determines the basic outcome.


# Encounter Data
encounters = [
    "Alien",
    "Space Pirate",
    "Asteroid Creature"
]


# Encounter Function

def encounter(player):
    enemy = encounters[0]

    print("\nYou encountered:", enemy)

    print("1. Fight")
    print("2. Escape")

    choice = input("Choose an action: ")

    if choice == "1":
        print("You chose to fight.")
        print("The encounter is resolved.")

    elif choice == "2":
        print("You escaped the encounter.")

    else:
        print("Invalid choice.")


'''

'''

# ==========================================
# Fourth Person - Score / Health / Progress
# ==========================================

# Planning
# The game tracks the player's score and health.
# The game checks whether the player can continue
# or whether they have reached an ending.


# Game State
game_state = {
    "score": 0,
    "health": 100,
    "progress": 0
}


# Update Score

def update_score(game_state):
    game_state["score"] += 10
    game_state["progress"] += 1

    print("Score:", game_state["score"])
    print("Progress:", game_state["progress"])


# Check Game State
def check_game_state(game_state):

    if game_state["health"] <= 0:
        print("Game over.")

    elif game_state["progress"] >= 3:
        print("You reached the end of the game.")

    else:
        print("The game continues.")




'''
