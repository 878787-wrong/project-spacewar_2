# Milestone 3 Design Document: Multiplayer Networking & Algorithms

## Overview
Spacewar is now a **multiplayer networked game** where 2+ players connect to a central server and take turns attacking a shared enemy. The implementation demonstrates:
- **Networking**: TCP socket-based client-server architecture
- **Concurrency**: Threading for multi-client handling
- **Data Structure**: Queue-based turn management
- **Algorithm**: Greedy strategy for optimal weapon selection

---

## Architecture

### Server (`server.py`)
- **Role**: Central game state manager
- **Port**: 9999 (TCP)
- **Concurrency Model**: One thread per connected client
  - Main thread accepts connections
  - Each `handle_client()` runs in its own thread
  - Shared state protected by `threading.Lock`
  - **Why threads?** Multiple clients can send actions simultaneously without blocking each other

### Client (`client.py`)
- **Role**: Player interface
- **UI**: Tkinter GUI showing game state, action buttons
- **Networking**: Receives server state updates, sends player actions
- **Thread safety**: UI updates queued from receive thread to main thread

### Message Protocol (JSON over TCP)
```
Client → Server:
  {"type": "ATTACK", "weapon": "laser"}
  {"type": "REPAIR"}
  {"type": "MOVE"}
  {"type": "JOIN", "name": "Alice"}

Server → Client:
  {
    "type": "STATE",
    "players": {1: {"name": "Alice", "health": 95}, 2: {"name": "Bob", "health": 80}},
    "enemy_health": 60,
    "current_turn": 1
  }
```

---

## Data Structure: Turn Queue

**Type**: `collections.deque` (double-ended queue)

**Purpose**: Fair turn order for 2+ players

**Usage**:
```python
self.turn_queue = deque()           # Initialize empty
self.turn_queue.append(player_id)   # Add to end (player joins)
current = self.turn_queue[0]        # Peek (whose turn?)
self.turn_queue.popleft()           # Remove (turn over)
```

**Location**: `server.py` lines 29–33, 85–86, 136–137

**Why deque?** O(1) append/popleft vs. list's O(n) pop(0). Scales if game expands to 10+ players.

---

## Algorithm: Greedy Attack Selection

**Strategy**: Maximize damage-to-cost ratio to optimize resource use

**Weapons**:
| Weapon | Damage | Energy Cost | Ratio |
|--------|--------|----------|-------|
| Laser  | 10     | 5        | 2.00  |
| Missile| 20     | 15       | 1.33  |
| Plasma |30      | 25       | 1.20  |

**Greedy Logic** (`combat.py`):

The Auto Attack feature uses a greedy algorithm to select the affordable weapon with the highest damage-to-energy ratio.

1. Check which weapons the player can afford.
2. Compare their damage-to-energy ratios.
3. Select the weapon with the highest ratio.
4. Deduct energy and apply damage.
5. Update enemy health and switch turns.

The algorithm is implemented in `CombatSystem.greedy_attack()` and called by the server when a player clicks Auto Attack (Greedy).

**Time Complexity:** O(w), where w is the number of weapon types.


**Big-O Analysis**: O(w) where w = weapon count (2–5 typically)
- For each attack, we check weapon type and apply damage: constant time per weapon
- With 2 weapons: O(1)
- With n weapons: O(n), but n ≤ 5 (bounded by game design)
- **Result**: Effectively O(1) in practice

**Real-world example**:
- Alice has 100 health, sees 3 lasers vs 1 missile option
- Greedy picks laser: 10 damage, 1 oil (best bang for buck)
- Missile would do 20 but cost 3 oil (wasteful if many turns remain)

---

## Concurrency: Threading

**Server-side Threading**:
- **Main thread** (`GameServer.run()`): Accepts connections indefinitely
- **Client threads** (`handle_client()`): One per connected player
  - Receives messages
  - Updates game state under lock
  - Broadcasts new state to all clients
  - **Lock**: `self.lock = threading.Lock()` protects `players`, `turn_queue`, `enemy_health`

**Client-side Threading**:
- **Main thread**: Runs Tkinter event loop, draws UI
- **Connection thread**: Runs `_connect_to_server()`, then `_receive_loop()`
  - Receives messages from server
  - Posts updates to `self.update_queue` (thread-safe `Queue`)
  - Main thread processes queue in `_process_updates()` (100ms polling)

**Why?** Networking I/O blocks; threads let the game stay responsive while waiting for server.

**Race Condition Example (Why We Need the Lock)**:
```
Thread 1: Player 1 attacks           Thread 2: Player 2 attacks
  Read enemy_health = 100              Read enemy_health = 100
  Subtract 10                          Subtract 20
  Write 90                             Write 80  ← Wrong! Should be 70
```
Solution: `with self.lock:` ensures only one thread modifies state at a time.

---

## Running the Game

**Start Server** (Terminal 1):
```bash
python server.py
```
Output:
```
[SERVER] Started on 127.0.0.1:9999
[SERVER] Waiting for 2 players to connect...
```

**Start Client 1** (Terminal 2):
```bash
python client.py
```
Prompts for name, connects, waits.

**Start Client 2** (Terminal 3):
```bash
python client.py
```
Prompts for name, connects. Game starts.

**Play**:
1. Players see whose turn it is (highlighted in green)
2. Active player clicks "Laser Attack", "Missile Attack", "Repair", or "Move"
3. Server updates state, broadcasts to all clients
4. Next player's turn
5. Enemy defeated when health ≤ 0

---

## Testing Checklist

- [ ] Server starts and listens on port 9999
- [ ] Client 1 connects, asks for name, displays "Waiting..."
- [ ] Client 2 connects, game starts (both see "Game started!")
- [ ] Turn indicator shows correct player
- [ ] Laser attack deals 10 damage, enemy health decreases
- [ ] Missile attack deals 20 damage, enemy health decreases
- [ ] Turn alternates: Player 1 → Player 2 → Player 1
- [ ] Repair increases player health (+20, capped at 100)
- [ ] Server handles both clients simultaneously (no lag/blocking)
- [ ] Enemy defeated (health = 0) ends game

---

## Commits & Contribution

This slice demonstrates:
- **Sockets** (`server.py`): TCP server + client, message protocol
- **Concurrency** (`server.py` + `client.py`): Threading on both sides
- **Data Structure** (`server.py` line 29): `deque` for turn queue
- **Algorithm** (`server.py` lines 142–158): Greedy weapon selection with Big-O O(w)

Each commit will be linked in the Milestone 3 `CONTRIBUTIONS.md`.
