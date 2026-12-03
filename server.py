"""
Spaceship Game Server - Milestone 3
Handles multiplayer game with socket networking and threading.

Features:
- TCP socket server on port 9999
- Threaded client handlers (concurrency)
- Turn queue (deque data structure) for fair turn order
- Greedy algorithm for optimal attack selection
"""

import socket
import threading
import json
from collections import deque
import time
from combat import CombatSystem
HOST = "127.0.0.1"
PORT = 9999
ENEMY_HEALTH = 100


class GameServer:
    def __init__(self, exclusive=False):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if exclusive and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((HOST, PORT))
        self.server.listen(2)

        # Game state
        self.players = {}  # {player_id: {"name": str, "health": int, "socket": socket}}
        self.turn_queue = deque()  # Queue of player IDs whose turn it is
        self.enemy_health = ENEMY_HEALTH
        self.combat = CombatSystem()
        self.lock = threading.Lock()  # Protect shared state from race conditions
        self.player_counter = 0

        print(f"[SERVER] Started on {HOST}:{PORT}")
        print(f"[SERVER] Waiting for 2 players to connect...\n")

    def broadcast(self, message):
        """Send game state to all connected clients."""
        with self.lock:
            payload = {
                "type": "STATE",
                "players": {pid: {"name": p["name"], "health": p["health"]}
                           for pid, p in self.players.items()},
                "enemy_health": self.enemy_health,
                "current_turn": self.turn_queue[0] if self.turn_queue else None,
            }
        
        message_json = json.dumps(payload)
        disconnected = []
        
        for pid, player in self.players.items():
            try:
                player["socket"].sendall(message_json.encode() + b"\n")
            except (ConnectionResetError, BrokenPipeError):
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
                    "combat": CombatSystem()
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

    def _handle_attack(self, player_id, message):
        """
        Process attack action.
        Greedy algorithm: pick attack with best damage-to-cost ratio.
        """
        with self.lock:
            # Only allow action if it's this player's turn
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

      
            weapon = message.get("weapon", "laser")

            # Validate the selected weapon
            if weapon not in ("laser", "missile", "auto"):
                return

            

            # Use the player's combat system
            combat = self.players[player_id]["combat"]

            # Calculate damage and energy usage
            
            if weapon == "auto":
                new_health, result, selected_weapon = combat.greedy_attack(
                    self.enemy_health
                )
                if selected_weapon is not None:
                    weapon = selected_weapon
            else:
                new_health, result = combat.attack(
                    weapon, self.enemy_health
                )


            # Do not consume a turn if energy is insufficient
            if result == "Not enough energy":
                print(f"[SERVER] {result}")
                return

            # Update the enemy's health
            self.enemy_health = new_health

            # Move the player to the back of the turn queue
            self.turn_queue.popleft()

            if self.enemy_health > 0:
                self.turn_queue.append(player_id)
            else:
                print(
                    f"[SERVER] Enemy defeated! "
                    f"Players: {list(self.players.keys())}"
                )

            print(
                f"[SERVER] {self.players[player_id]['name']} "
                f"attacked with {weapon}. {result} "
                f"Enemy health: {self.enemy_health}"
                f"Energy remaining: {combat.energy}"
            )

           
                  

        self.broadcast("")

    def _handle_repair(self, player_id):
        """Process repair action."""
        with self.lock:
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

            if player_id in self.players:
                self.players[player_id]["health"] = min(100, self.players[player_id]["health"] + 20)
            
            self.turn_queue.popleft()
            if self.enemy_health > 0:
                self.turn_queue.append(player_id)

            print(f"[SERVER] {self.players[player_id]['name']} repaired. "
                  f"Health: {self.players[player_id]['health']}")

        self.broadcast("")

    def _handle_move(self, player_id, message):
        """Process move action."""
        with self.lock:
            if not self.turn_queue or self.turn_queue[0] != player_id:
                return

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
                # Create a new thread for each client (concurrency)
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
