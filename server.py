
"""
Spaceship Game Server - Milestone 3
Handles multiplayer game with socket networking and threading.

Features:
- TCP socket server on port 9999
- Threaded client handlers (concurrency)
- Turn queue (deque data structure) for fair turn order
- Greedy algorithm for optimal attack selection
- Smart repair using a greedy algorithm
- Undo repair using a stack
- Thread-safe repair and undo socket handlers
"""

import socket
import threading
import json
from collections import deque
import time

# MY CONTRIBUTION: Imports my repair system
from repair import RepairSystem

HOST = "127.0.0.1"
PORT = 9999
ENEMY_HEALTH = 100


class GameServer:
    def __init__(self):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((HOST, PORT))
        self.server.listen(2)

        # Game state
        self.players = {}
        self.turn_queue = deque()
        self.enemy_health = ENEMY_HEALTH
        self.lock = threading.Lock()
        self.player_counter = 0

        # MY CONTRIBUTION: Prevents threads from broadcasting simultaneously
        self.broadcast_lock = threading.Lock()

        print(f"[SERVER] Started on {HOST}:{PORT}")
        print(f"[SERVER] Waiting for 2 players to connect...\n")

    def broadcast(self, message):
        """Send game state to all connected clients."""

        # MY CONTRIBUTION: Allows only one broadcast at a time
        with self.broadcast_lock:

            # Protects the shared game state while reading it
            with self.lock:
                payload = {
                    "type": "STATE",
                    "players": {
                        pid: {
                            "name": p["name"],
                            "health": p["health"],

                            # MY CONTRIBUTION: Sends available repair kits
                            "repair_kits": p["repair_system"].kits.copy(),

                            # Tells the client if an undo is available
                            "can_undo": bool(p["repair_system"].history)
                        }
                        for pid, p in self.players.items()
                    },
                    "enemy_health": self.enemy_health,
                    "current_turn": self.turn_queue[0] if self.turn_queue else None,
                }

                # Copies the player list while it is protected by the lock
                connected_players = list(self.players.items())

            message_json = json.dumps(payload)
            disconnected = []

            # Uses the copied list to avoid changes during iteration
            for pid, player in connected_players:
                try:
                    player["socket"].sendall(message_json.encode() + b"\n")

                # Handles socket errors when a player disconnects
                except OSError:
                    disconnected.append(pid)

            for pid in disconnected:
                self._disconnect_player(pid)

    def _disconnect_player(self, player_id):
        """Remove player from game and clean up."""
        with self.lock:
            if player_id in self.players:
                try:
                    self.players[player_id]["socket"].close()
                except:
                    pass
                del self.players[player_id]

            if player_id in self.turn_queue:
                self.turn_queue.remove(player_id)

        print(f"[SERVER] Player {player_id} disconnected.")

    def handle_client(self, client_socket, client_id):
        """Handle a single client in a separate thread."""
        try:
            # Receive player name
            name_message = client_socket.recv(1024).decode().strip()
            player_data = json.loads(name_message)
            player_name = player_data.get("name", f"Player{client_id}")

            with self.lock:
                self.players[client_id] = {
                    "name": player_name,
                    "health": 100,
                    "socket": client_socket,

                    # MY CONTRIBUTION: Gives each player their own repair system
                    "repair_system": RepairSystem()
                }
                self.turn_queue.append(client_id)

            print(f"[SERVER] Player {client_id} ({player_name}) joined. Total: {len(self.players)}")

            if len(self.players) == 2:
                print(f"[SERVER] Game started! Turn order: {list(self.turn_queue)}\n")

            self.broadcast("")

            # Main message loop
            buffer = ""
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break

                buffer += data.decode()

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)

                    if not line.strip():
                        continue

                    try:
                        message = json.loads(line)
                        self._handle_message(client_id, message)
                    except json.JSONDecodeError:
                        pass

        except Exception as e:
            print(f"[SERVER] Error with player {client_id}: {e}")

        finally:
            self._disconnect_player(client_id)

    def _handle_message(self, player_id, message):
        """Process incoming message from a client."""
        msg_type = message.get("type")

        if msg_type == "ATTACK":
            self._handle_attack(player_id, message)

        elif msg_type == "REPAIR":
            self._handle_repair(player_id)

        elif msg_type == "MOVE":
            self._handle_move(player_id, message)

        # MY CONTRIBUTION: Recognizes a smart repair socket message
        elif msg_type == "SMART_REPAIR":

            # Calls my smart repair handler
            self._handle_smart_repair(player_id)

        # MY CONTRIBUTION: Recognizes an undo repair socket message
        elif msg_type == "UNDO_REPAIR":

            # Calls my undo repair handler
            self._handle_undo_repair(player_id)

    def _handle_attack(self, player_id, message):
        """
        Process attack action.
        Greedy algorithm for optimal attack selection.
        """
        with self.lock:

            # Only allow action if it's this player's turn
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

            weapon = message.get("weapon", "laser")

            if weapon == "laser":
                damage = 10
                oil_cost = 1

            elif weapon == "missile":
                damage = 20
                oil_cost = 3

            else:
                damage = 10
                oil_cost = 1

            self.enemy_health = max(0, self.enemy_health - damage)

            # MY CONTRIBUTION: Clears undo history before ending the turn
            self.players[player_id]["repair_system"].clear_history()

            # MY CONTRIBUTION: Enemy damages the player if it survives
            if self.enemy_health > 0:

                # Reduces player health by 15 without killing the player
                self.players[player_id]["health"] = max(
                    1, self.players[player_id]["health"] - 15
                )

            # Dequeue this player
            self.turn_queue.popleft()

            if self.enemy_health > 0:
                self.turn_queue.append(player_id)
            else:
                print(f"[SERVER] Enemy defeated! Players: {list(self.players.keys())}")

            print(f"[SERVER] {self.players[player_id]['name']} attacked with {weapon}. "
                  f"Enemy health: {self.enemy_health}")

        self.broadcast("")

    def _handle_repair(self, player_id):
        """Process repair action."""

        # MY CONTRIBUTION: Connects the existing repair button to smart repair
        self._handle_smart_repair(player_id)

    # =====================================================
    # MY CONTRIBUTION: SMART REPAIR
    # Socket programming + greedy algorithm + concurrency
    # =====================================================

    # Handles the smart repair request received from a client
    def _handle_smart_repair(self, player_id):

        # Locks shared game data to prevent race conditions
        with self.lock:

            # Checks that the player still exists
            if player_id not in self.players:
                return

            # Checks that it is currently this player's turn
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

            # Prevents repairs after the enemy has been defeated
            if self.enemy_health <= 0:
                return

            # Gets the player's information from the dictionary
            player = self.players[player_id]

            # Gets the player's current health
            old_health = player["health"]

            # Gets this player's individual repair system
            repair_system = player["repair_system"]

            # Uses the greedy algorithm to repair the player
            new_health = repair_system.smart_repair(old_health)

            # Updates the player's health
            player["health"] = new_health

            # Prints the result in the server terminal
            print(f"[SERVER] {player['name']} smart repair: "
                  f"{old_health} -> {new_health} HP")

        # Sends the updated game state after releasing the lock
        self.broadcast("")

    # =====================================================
    # MY CONTRIBUTION: UNDO REPAIR
    # Socket programming + stack + concurrency
    # =====================================================

    # Handles an undo repair request received from a client
    def _handle_undo_repair(self, player_id):

        # Protects shared game data from other threads
        with self.lock:

            # Checks that the player still exists
            if player_id not in self.players:
                return

            # Checks that it is currently this player's turn
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

            # Prevents undo actions after the game ends
            if self.enemy_health <= 0:
                return

            # Gets the player's information
            player = self.players[player_id]

            # Gets the player's current health
            old_health = player["health"]

            # Gets the player's individual repair system
            repair_system = player["repair_system"]

            # Uses the stack to restore the previous repair state
            new_health = repair_system.undo_repair(old_health)

            # Updates the player's health
            player["health"] = new_health

            # Prints the result in the server terminal
            print(f"[SERVER] {player['name']} undo repair: "
                  f"{old_health} -> {new_health} HP")

        # Sends the restored game state to all clients
        self.broadcast("")

    def _handle_move(self, player_id, message):
        """Process move action."""
        with self.lock:
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

            # MY CONTRIBUTION: Prevents undoing repairs from previous turns
            self.players[player_id]["repair_system"].clear_history()

            self.turn_queue.popleft()

            if self.enemy_health > 0:
                self.turn_queue.append(player_id)

            print(f"[SERVER] {self.players[player_id]['name']} moved.")

        self.broadcast("")

    def run(self):
        """Accept client connections indefinitely."""
        try:
            while True:
                client_socket, addr = self.server.accept()
                self.player_counter += 1

                # Create a new thread for each client
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, self.player_counter),
                    daemon=True
                )

                client_thread.start()

        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")

        finally:
            self.server.close()


if __name__ == "__main__":
    server = GameServer()
    server.run()
