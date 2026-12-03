
"""
Spaceship Game Client - Milestone 3
Tkinter GUI that connects to the multiplayer server.

Features:
- Connects to server via TCP socket
- Displays game state (health, enemy health, whose turn)
- Send actions: ATTACK, REPAIR, MOVE
- Responsive UI with thread-safe updates
- Smart repair using greedy algorithm
- Undo repair using stack
- Displays available repair kits
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
import socket
import json
import threading
import time

# MY CONTRIBUTION: Imports Empty to safely check the queue
from queue import Queue, Empty

HOST = "127.0.0.1"
PORT = 9999
WIDTH, HEIGHT = 640, 480


class GameClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Spaceship Game - Multiplayer")

        # MY CONTRIBUTION: Makes room for the new repair buttons
        self.root.geometry(f"{WIDTH}x{HEIGHT + 120}")

        self.root.resizable(False, False)

        # Socket
        self.socket = None
        self.player_name = None
        self.player_id = None
        self.connected = False

        # Game state (from server)
        self.game_state = {
            "players": {},
            "enemy_health": 100,
            "current_turn": None,
        }

        # Thread-safe queue for UI updates
        self.update_queue = Queue()

        # UI
        self.canvas = tk.Canvas(
            root, width=WIDTH, height=HEIGHT, bg="black"
        )
        self.canvas.pack()

        self.info_label = tk.Label(
            root, text="Connecting...", fg="white", bg="black"
        )
        self.info_label.pack()

        # Button frame
        button_frame = tk.Frame(root, bg="black")
        button_frame.pack()

        self.laser_btn = tk.Button(
            button_frame,
            text="Laser Attack (10 dmg)",
            command=self._attack_laser,
            state="disabled"
        )
        self.laser_btn.pack(side="left", padx=5)

        self.missile_btn = tk.Button(
            button_frame,
            text="Missile Attack (20 dmg)",
            command=self._attack_missile,
            state="disabled"
        )
        self.missile_btn.pack(side="left", padx=5)

        self.move_btn = tk.Button(
            button_frame,
            text="Move",
            command=self._move,
            state="disabled"
        )
        self.move_btn.pack(side="left", padx=5)

        # =====================================================
        # MY CONTRIBUTION: REPAIR BUTTONS
        # =====================================================

        # Creates a separate row for the repair buttons
        repair_frame = tk.Frame(root, bg="black")

        # Displays the repair button row
        repair_frame.pack(pady=5)

        # Creates the smart repair button
        self.repair_btn = tk.Button(
            repair_frame,

            # Sets the text displayed on the button
            text="Smart Repair",

            # Calls the repair method when clicked
            command=self._repair,

            # Disables the button until it is the player's turn
            state="disabled"
        )

        # Displays the smart repair button
        self.repair_btn.pack(side="left", padx=5)

        # Creates the undo repair button
        self.undo_btn = tk.Button(
            repair_frame,

            # Sets the text displayed on the button
            text="Undo Repair",

            # Calls the undo method when clicked
            command=self._undo_repair,

            # Disables the button until undo is available
            state="disabled"
        )

        # Displays the undo repair button
        self.undo_btn.pack(side="left", padx=5)

        # MY CONTRIBUTION: Asks for the name on the main GUI thread
        # Tkinter dialogs should not run in background threads
        self.player_name = simpledialog.askstring(
            "Join Game",
            "Enter your player name (use a unique name):",
            parent=self.root
        )

        # Provides a default name if nothing is entered
        if not self.player_name:
            self.player_name = "Player"

        # Start connection in background thread
        connect_thread = threading.Thread(
            target=self._connect_to_server,
            daemon=True
        )
        connect_thread.start()

        # Start UI update loop
        self._process_updates()

    def _connect_to_server(self):
        """Connect to server."""
        try:
            self.socket = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            )

            self.socket.connect((HOST, PORT))
            self.connected = True

            # Send player name to server
            join_message = json.dumps({
                "type": "JOIN",
                "name": self.player_name
            })

            self.socket.sendall(
                join_message.encode() + b"\n"
            )

            self.update_queue.put((
                "log", f"Connected as {self.player_name}"
            ))

            # Receive messages from server
            self._receive_loop()

        except Exception as e:
            self.connected = False
            self.update_queue.put((
                "error", f"Failed to connect: {e}"
            ))

    def _receive_loop(self):
        """Continuously receive messages from server."""

        # MY CONTRIBUTION: Stores incoming socket data as bytes
        buffer = b""

        try:
            while self.connected:
                data = self.socket.recv(1024)

                if not data:
                    break

                # Adds received bytes to the buffer
                buffer += data

                # Processes complete messages ending in a newline
                while b"\n" in buffer:

                    # Separates one complete message
                    line, buffer = buffer.split(b"\n", 1)

                    if not line.strip():
                        continue

                    try:
                        # Converts the complete message into a dictionary
                        message = json.loads(line.decode())

                        if message.get("type") == "STATE":
                            self.update_queue.put((
                                "state", message
                            ))

                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass

        except Exception as e:
            if self.connected:
                self.update_queue.put((
                    "error", f"Connection lost: {e}"
                ))

        finally:
            self.connected = False

            # MY CONTRIBUTION: Tells the GUI that the connection ended
            self.update_queue.put((
                "log", "Disconnected from server"
            ))

    def _process_updates(self):
        """Process UI updates from queue (thread-safe)."""
        try:
            while True:
                msg_type, data = self.update_queue.get_nowait()

                if msg_type == "state":
                    self.game_state = data

                    # MY CONTRIBUTION: Gets the current player's ID
                    current_turn = self.game_state["current_turn"]

                    # JSON dictionary keys are strings
                    # Converts the turn ID to a string so they match
                    if current_turn is not None:
                        self.game_state["current_turn"] = str(
                            current_turn
                        )

                    # Updates the GUI on the main thread
                    self._update_ui()

                elif msg_type == "log":
                    self.info_label.config(text=data)

                    # Refreshes buttons if the connection ended
                    self._update_ui()

                elif msg_type == "error":
                    messagebox.showerror("Error", data)
                    self._update_ui()

        # MY CONTRIBUTION: Only catches an empty queue
        # This avoids hiding unrelated programming errors
        except Empty:
            pass

        self.root.after(100, self._process_updates)

    def _update_ui(self):
        """Draw game state on canvas."""
        c = self.canvas
        c.delete("all")

        # Background
        c.create_rectangle(
            0, 0, WIDTH, HEIGHT, fill="black"
        )

        # Title
        c.create_text(
            WIDTH // 2, 20,
            text="SPACEWAR MULTIPLAYER",
            fill="yellow",
            font=("Arial", 16, "bold")
        )

        # MY CONTRIBUTION: Stores this client's player information
        my_player = {}

        # Player info
        y_offset = 60

        for pid, player in self.game_state["players"].items():

            color = (
                "lime"
                if pid == self.game_state["current_turn"]
                else "white"
            )

            is_you = (
                " (YOU)"
                if self.player_name == player["name"]
                else ""
            )

            # MY CONTRIBUTION: Finds this client's player data
            if self.player_name == player["name"]:

                # Stores this player's information
                my_player = player

                # Stores this player's ID
                self.player_id = pid

            c.create_text(
                20, y_offset,
                anchor="nw",
                text=f"{player['name']}{is_you}: "
                     f"{player['health']} HP",
                fill=color,
                font=("Arial", 12)
            )

            y_offset += 30

        # Enemy info
        c.create_text(
            20, y_offset + 20,
            anchor="nw",
            text=f"Enemy Health: "
                 f"{self.game_state['enemy_health']} HP",
            fill="red",
            font=("Arial", 14, "bold")
        )

        # =====================================================
        # MY CONTRIBUTION: REPAIR INVENTORY DISPLAY
        # =====================================================

        # Gets this player's remaining repair kits from the server
        kits = my_player.get("repair_kits", [])

        # Checks whether any kits remain
        if kits:

            # Converts each kit into readable text
            kit_text = ", ".join(
                f"+{kit} HP" for kit in kits
            )

        else:

            # Displays a message when all kits have been used
            kit_text = "No repair kits remaining"

        # Displays the repair inventory on the canvas
        c.create_text(
            20, y_offset + 65,
            anchor="nw",
            text=f"Your repair kits: {kit_text}",
            fill="cyan",
            font=("Arial", 12, "bold")
        )

        # Checks whether the player's undo stack contains a repair
        can_undo = my_player.get("can_undo", False)

        # Creates a message describing undo availability
        undo_text = (
            "Undo available"
            if can_undo
            else "No repair to undo"
        )

        # Displays the undo status on the canvas
        c.create_text(
            20, y_offset + 95,
            anchor="nw",
            text=undo_text,
            fill="cyan",
            font=("Arial", 12)
        )

        # Turn indicator
        if self.game_state["current_turn"]:

            current_player = self.game_state["players"].get(
                self.game_state["current_turn"], {}
            )

            current_name = current_player.get(
                "name", "Unknown"
            )

            is_my_turn = current_name == self.player_name

            turn_text = (
                "YOUR TURN - Choose an action!"
                if is_my_turn
                else f"{current_name}'s turn"
            )

            turn_color = "lime" if is_my_turn else "white"

            c.create_text(
                WIDTH // 2, HEIGHT - 100,
                text=turn_text,
                fill=turn_color,
                font=("Arial", 12, "bold")
            )

        # MY CONTRIBUTION: Displays victory when the enemy is defeated
        if self.game_state["enemy_health"] <= 0:
            c.create_text(
                WIDTH // 2, HEIGHT - 150,
                text="VICTORY! Enemy defeated!",
                fill="yellow",
                font=("Arial", 16, "bold")
            )

        # Ship graphic (simple triangle)
        ship_x, ship_y = WIDTH // 2, HEIGHT - 50

        c.create_polygon(
            ship_x, ship_y - 15,
            ship_x - 12, ship_y + 12,
            ship_x + 12, ship_y + 12,
            fill="blue",
            outline="white"
        )

        # =====================================================
        # MY CONTRIBUTION: SAFE BUTTON STATES
        # =====================================================

        # Checks whether it is this player's turn
        is_my_turn = (
            self.player_id is not None
            and self.player_id == self.game_state["current_turn"]
        )

        # Checks whether the game is still running
        game_active = self.game_state["enemy_health"] > 0

        # Checks whether the player is allowed to act
        can_act = (
            is_my_turn
            and self.connected
            and game_active
        )

        # Enables or disables the attack and move buttons
        for btn in [
            self.laser_btn,
            self.missile_btn,
            self.move_btn
        ]:
            btn.config(
                state="normal" if can_act else "disabled"
            )

        # Gets the player's current health
        health = my_player.get("health", 100)

        # Allows repair only if the player is damaged and has kits
        can_repair = (
            can_act
            and health < 100
            and bool(kits)
        )

        # Enables or disables the smart repair button
        self.repair_btn.config(
            state="normal" if can_repair else "disabled"
        )

        # Enables undo only if the player has a saved repair
        self.undo_btn.config(
            state="normal"
            if can_act and can_undo
            else "disabled"
        )

    def _send_action(self, action_data):
        """Send action to server."""
        try:
            if self.connected and self.socket:
                message = json.dumps(action_data)
                self.socket.sendall(
                    message.encode() + b"\n"
                )

        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to send action: {e}"
            )

    def _attack_laser(self):
        self._send_action({
            "type": "ATTACK",
            "weapon": "laser"
        })

    def _attack_missile(self):
        self._send_action({
            "type": "ATTACK",
            "weapon": "missile"
        })

    # =====================================================
    # MY CONTRIBUTION: SOCKET PROGRAMMING
    # =====================================================

    # Runs when the player clicks Smart Repair
    def _repair(self):

        # Sends the smart repair request to the server
        self._send_action({"type": "SMART_REPAIR"})

    # Runs when the player clicks Undo Repair
    def _undo_repair(self):

        # Sends the undo repair request to the server
        self._send_action({"type": "UNDO_REPAIR"})

    def _move(self):
        self._send_action({"type": "MOVE"})

    def on_closing(self):
        """Clean up on window close."""
        self.connected = False

        if self.socket:
            try:
                self.socket.close()
            except:
                pass

        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    client = GameClient(root)
    root.protocol("WM_DELETE_WINDOW", client.on_closing)
    root.mainloop()
