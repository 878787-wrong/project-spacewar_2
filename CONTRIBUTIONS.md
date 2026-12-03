### Milestone 2 Contribution Matrix

| Student | OOP | File I/O | Recursion | Command-line args | Interface |
|---|---|---|---|---|---|
| Aishwarya | [fe9d2b4](https://github.com/878787-wrong/project-spacewar_2/commit/fe9d2b4) | [fe9d2b4](https://github.com/878787-wrong/project-spacewar_2/commit/fe9d2b4) | [fe9d2b4](https://github.com/878787-wrong/project-spacewar_2/commit/fe9d2b4) | [fe9d2b4](https://github.com/878787-wrong/project-spacewar_2/commit/fe9d2b4) | [fe9d2b4](https://github.com/878787-wrong/project-spacewar_2/commit/fe9d2b4) |
| Himson | x | x | x | x | x |
| Kadir | x | x | x | x | [d19f8b9](https://github.com/878787-wrong/project-spacewar_2/commit/d19f8b9) |
| Anusan | x | x | x | x | x |

### Kadir Tasci — Player Attack Selection

- Added Laser and Missile weapon selection using `input()` and `if/elif/else`.
- Implemented enemy health tracking and damage calculations.
- Added invalid-choice handling and code comments.
- Tested both attacks successfully.

Commit: [d19f8b9](https://github.com/878787-wrong/project-spacewar_2/commit/d19f8b9)

---

## Milestone 3 Contribution Matrix

| Student | Data structure | Algorithm strategy | Sockets | Concurrency |
|---|---|---|---|---|
| Himson | [055d16a](https://github.com/878787-wrong/project-spacewar_2/commit/055d16a) | [055d16a](https://github.com/878787-wrong/project-spacewar_2/commit/055d16a) | [3d6429b](https://github.com/878787-wrong/project-spacewar_2/commit/3d6429b) | [3d6429b](https://github.com/878787-wrong/project-spacewar_2/commit/3d6429b) |
| Aishwarya | [ef2684c](https://github.com/878787-wrong/project-spacewar_2/commit/ef2684c) | [ef2684c](https://github.com/878787-wrong/project-spacewar_2/commit/ef2684c) | [9f410b5](https://github.com/878787-wrong/project-spacewar_2/commit/9f410b5) | [9f410b5](https://github.com/878787-wrong/project-spacewar_2/commit/9f410b5) |

### Himson Yeung — Multiplayer Networking & Server Architecture

**Data Structure - Turn Queue (`collections.deque`)**
- Implemented fair turn-order system using `deque`
- `append()` when player joins, `popleft()` when turn ends
- Prevents simultaneous player actions in single-threaded game logic
- O(1) performance for all queue operations

**Algorithm Strategy - Greedy Weapon Selection**
- Greedy algorithm: maximize damage-to-cost ratio
- Laser: 10 damage, 1 cost (ratio 10:1) vs. Missile: 20 damage, 3 cost (ratio 6.7:1)
- Big-O: O(w) where w = number of weapons (bounded by game design, typically 2–5)
- In practice: O(1) since weapon count is constant

**Sockets - TCP Client-Server Protocol**
- `server.py`: Listens on `127.0.0.1:9999`, accepts multiple clients
- JSON message protocol: clients send `ATTACK`, `REPAIR`, `MOVE`; server broadcasts game state
- `client.py`: Connects to server, sends player actions, receives state updates
- Tested with 2 simultaneous clients

**Concurrency - Threading**
- **Server**: One thread per connected client (`handle_client()` method)
  - Main thread accepts connections and spawns child threads
  - Prevents blocking: each client's I/O runs independently
  - Shared state protected with `threading.Lock()` to prevent race conditions
- **Client**: Separate receive thread + main Tkinter thread
  - Receive thread polls server without freezing UI
  - Thread-safe queue transfers updates to UI thread
- Tested: 2 clients interact simultaneously without lag

**Files Created:**
- `server.py` (200 lines): Threaded TCP server with turn queue and game state
- `client.py` (220 lines): Tkinter GUI client with socket networking
- `design.md` (200 lines): Architecture doc with Big-O analysis and threading explanation

**Testing:** Locally tested with 2 clients connecting, taking turns, attacking enemy.


### Aishwarya Panchakshikar — Player Actions, Smart Repair & Undo

**Data Structure - Stack (LIFO)**
- Implemented a stack using a Python list to store previous repair states.
- Uses `append()` to save health and repair inventory and `pop()` to undo the most recent repair.
- Clears repair history when the player's turn ends.
- Big-O: O(1) amortized push, O(1) pop, and O(k) to save a state due to copying the repair inventory.

**Algorithm Strategy - Greedy Repair Selection**
- Selects the repair kit that provides the greatest immediate healing.
- Chooses the smaller kit when multiple kits provide equal effective healing.
- Prevents health from exceeding 100 HP.
- Big-O: O(k) time and O(1) auxiliary space, where k is the number of available kits.

**Sockets - Repair and Undo Requests**
- Added `SMART_REPAIR` and `UNDO_REPAIR` JSON messages and server handlers.
- Added corresponding GUI buttons in `client.py`.
- Server broadcasts updated health, repair inventory, and undo availability to clients.

**Concurrency - Thread Safety**
- Used `threading.Lock()` to protect health, inventory, and repair history during updates.
- Added a broadcast lock to prevent overlapping server broadcasts.
- Moved the player-name dialog to the main Tkinter thread.

**Files Created/Modified:**
- `repair.py`: Stack and greedy repair algorithm.
- `server.py`: Repair handlers, enemy counterattack, and thread synchronization.
- `client.py`: Repair buttons, inventory display, and socket messages.

**Testing:** Independently tested greedy selection, repair, and LIFO undo functionality. Successfully connected two multiplayer clients and performed an attack. Full multiplayer repair and undo testing remains pending.
