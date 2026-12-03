"""
Spaceship Game Client - Milestone 3
Tkinter GUI that connects to the multiplayer server.

Features:
- Connects to server via TCP socket
- Displays game state (health, enemy health, whose turn)
- Send actions: ATTACK, REPAIR, MOVE
- Responsive UI with thread-safe updates
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
import socket
import json
import threading
import time
from queue import Queue

HOST = "127.0.0.1"
PORT = 9999
WIDTH, HEIGHT = 640, 350


class GameClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Spaceship Game - Multiplayer")
        self.root.geometry(f"{WIDTH}x{HEIGHT + 100}")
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
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
        self.canvas.pack()

        self.info_label = tk.Label(root, text="Connecting...", fg="white", bg="black")
        self.info_label.pack()

        # Button frame
        button_frame = tk.Frame(root, bg="black")
        button_frame.pack()

        self.laser_btn = tk.Button(button_frame, text="Laser Attack (10 dmg)",
                                   command=self._attack_laser, state="disabled")
        self.laser_btn.pack(side="left", padx=5)

        self.missile_btn = tk.Button(button_frame, text="Missile Attack (20 dmg)",
                                     command=self._attack_missile, state="disabled")
        self.missile_btn.pack(side="left", padx=5)
        
        self.auto_btn = tk.Button(
            button_frame,
            text="Auto Attack (Greedy)",
            command=self._attack_auto,
            state="disabled"
        )
        self.auto_btn.pack(side="left", padx=5)

        self.repair_btn = tk.Button(button_frame, text="Repair (+20 health)",
                                    command=self._repair, state="disabled")
        self.repair_btn.pack(side="left", padx=5)

        self.move_btn = tk.Button(button_frame, text="Move",
                                  command=self._move, state="disabled")
        self.move_btn.pack(side="left", padx=5)

            # Ask for player name on the main thread
        self.player_name = simpledialog.askstring(
            "Join Game",
            "Enter your player name:",
            parent=self.root
        )

        if not self.player_name:
            self.player_name = "Player"

        # Connect to server in background
        connect_thread = threading.Thread(
            target=self._connect_to_server,
            daemon=True
        )
        connect_thread.start()    

        # Start UI update loop
        self._process_updates()

    def _connect_to_server(self):
        """Connect to server and ask for player name."""
        try:
           

            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((HOST, PORT))
            self.connected = True

            # Send player name to server
            join_message = json.dumps({"type": "JOIN", "name": self.player_name})
            self.socket.sendall(join_message.encode() + b"\n")

            self.update_queue.put(("log", f"Connected as {self.player_name}"))

            # Receive messages from server
            self._receive_loop()

        except Exception as e:
            self.update_queue.put(("error", f"Failed to connect: {e}"))
            self.connected = False

    def _receive_loop(self):
        """Continuously receive messages from server."""
        buffer = ""
        try:
            while self.connected:
                data = self.socket.recv(1024)
                if not data:
                    break

                buffer += data.decode()
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if not line.strip():
                        continue

                    try:
                        message = json.loads(line)
                        if message.get("type") == "STATE":
                            self.update_queue.put(("state", message))
                    except json.JSONDecodeError:
                        pass
        except Exception as e:
            self.update_queue.put(("error", f"Connection lost: {e}"))
        finally:
            self.connected = False

    def _process_updates(self):
        """Process UI updates from queue (thread-safe)."""
        try:
            while True:
                msg_type, data = self.update_queue.get_nowait()
                
                if msg_type == "state":
                    self.game_state = data
                    self._update_ui()
                elif msg_type == "log":
                    self.info_label.config(text=data)
                elif msg_type == "error":
                    messagebox.showerror("Error", data)

        except:
            pass

        self.root.after(100, self._process_updates)

    def _update_ui(self):
        """Draw game state on canvas."""
        c = self.canvas
        c.delete("all")

        # Background
        c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black")

        # Title
        c.create_text(WIDTH // 2, 20, text="SPACEWAR MULTIPLAYER", fill="yellow", font=("Arial", 16, "bold"))

        # Player info
        y_offset = 60
        for pid, player in self.game_state["players"].items():
            color = "lime" if pid == self.game_state["current_turn"] else "white"
            is_you = " (YOU)" if self.player_name == player["name"] else ""
            c.create_text(20, y_offset, anchor="nw", text=f"{player['name']}{is_you}: {player['health']} HP",
                         fill=color, font=("Arial", 12))
            y_offset += 30

        # Enemy info
        c.create_text(20, y_offset + 20, anchor="nw",
                     text=f"Enemy Health: {self.game_state['enemy_health']} HP",
                     fill="red", font=("Arial", 14, "bold"))

        # Turn indicator
        if self.game_state["current_turn"]:
            current_player = self.game_state["players"].get(str(self.game_state["current_turn"]), {})
            current_name = current_player.get("name", "Unknown")
            is_my_turn = current_name == self.player_name
            
            turn_text = f"🡢 {current_name}'s turn" if not is_my_turn else "🡢 YOUR TURN - Choose an action!"
            turn_color = "lime" if is_my_turn else "white"
            c.create_text(WIDTH // 2, HEIGHT - 100, text=turn_text, fill=turn_color,
                         font=("Arial", 12, "bold"))

        # Ship graphic (simple triangle)
        ship_x, ship_y = WIDTH // 2, HEIGHT - 50
        c.create_polygon(ship_x, ship_y - 15, ship_x - 12, ship_y + 12, ship_x + 12, ship_y + 12,
                        fill="blue", outline="white")

               # Update button states
        is_my_turn = (
            self.game_state["current_turn"] is not None
            and self.game_state["players"].get(
                str(self.game_state["current_turn"]), {}
            ).get("name") == self.player_name
        )

        
        # Enable buttons only during the player's turn
        for btn in [
            self.laser_btn,
            self.missile_btn,
            self.auto_btn,
            self.repair_btn,
            self.move_btn
        ]:
            btn.config(state="normal" if is_my_turn and self.connected else "disabled")


    def _send_action(self, action_data):
        """Send action to server."""
        try:
            if self.connected and self.socket:
                message = json.dumps(action_data)
                self.socket.sendall(message.encode() + b"\n")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send action: {e}")

    def _attack_laser(self):
        self._send_action({"type": "ATTACK", "weapon": "laser"})

    def _attack_missile(self):
        self._send_action({"type": "ATTACK", "weapon": "missile"})
    
    def _attack_auto(self):
        self._send_action({"type": "ATTACK", "weapon": "auto"})

    def _repair(self):
        self._send_action({"type": "REPAIR"})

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
