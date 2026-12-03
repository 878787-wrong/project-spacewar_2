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

#### Milestone 3 – Combat System Upgrade

- Created `combat.py` with the `CombatSystem` class.
- Implemented Laser, Missile, and Plasma weapon damage and energy costs.
- Added energy tracking, recharge, and shield defense methods.
- Implemented a greedy algorithm that selects the affordable weapon with the highest damage-to-energy ratio.
- Integrated the combat system into `server.py` for multiplayer attacks.
- Added an Auto Attack (Greedy) button in `client.py`.
- Tested automatic weapon selection, damage calculation, energy deduction, and turn switching.
- Updated `design.md` to document the greedy algorithm.

Commit: [d19f8b9](https://github.com/878787-wrong/project-spacewar_2/commit/d19f8b9)

---

## Milestone 3 Contribution Matrix

| Student | Data structure | Algorithm strategy | Sockets | Concurrency |
|---|---|---|---|---|
| Himson | [055d16a](https://github.com/878787-wrong/project-spacewar_2/commit/055d16a) | [055d16a](https://github.com/878787-wrong/project-spacewar_2/commit/055d16a) | [3d6429b](https://github.com/878787-wrong/project-spacewar_2/commit/3d6429b) | [3d6429b](https://github.com/878787-wrong/project-spacewar_2/commit/3d6429b) |
| Kadir | [a94df72](https://github.com/878787-wrong/project-spacewar_2/commit/a94df72) | [a94df72](https://github.com/878787-wrong/project-spacewar_2/commit/a94df72) | [a94df72](https://github.com/878787-wrong/project-spacewar_2/commit/a94df72) | — |
| Aishwarya | [eb8c917](https://github.com/878787-wrong/project-spacewar_2/commit/eb8c917) | [eb8c917](https://github.com/878787-wrong/project-spacewar_2/commit/eb8c917) | [9f410b5](https://github.com/878787-wrong/project-spacewar_2/commit/9f410b5) | [9f410b5](https://github.com/878787-wrong/project-spacewar_2/commit/9f410b5) |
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

### Kadir Tasci — Combat System & Greedy Auto Attack

**Data Structure – Weapon Dictionary**

- Used a Python dictionary to store weapon damage and energy costs.
- Laser: 10 damage, 5 energy.
- Missile: 20 damage, 15 energy.
- Plasma: 30 damage, 25 energy.

**Algorithm Strategy – Greedy Weapon Selection**

- Implemented `greedy_attack()` in `combat.py`.
- Checks which weapons the player can afford.
- Calculates each weapon's damage-to-energy ratio.
- Selects the affordable weapon with the highest ratio.
- Time complexity: O(w), where w is the number of weapons.

**Combat System – Object-Oriented Programming**

- Created the `CombatSystem` class.
- Implemented `attack()`, `recharge()`, and `defend()` methods.
- Added energy tracking and shield defense.

**Multiplayer Integration**

- Integrated the combat system into `server.py`.
- Added automatic weapon selection to the existing attack protocol.
- Added an Auto Attack (Greedy) button in `client.py`.

**Testing**

- Tested the combat system with two connected clients.
- Verified automatic weapon selection, damage calculation, energy deduction, and turn switching.
- Verified Python syntax.

**GitHub Commit:** [a94df72](https://github.com/878787-wrong/project-spacewar_2/commit/a94df72)

### Aishwarya Panchakshikar — Player Actions, Smart Repair & Undo

**Data Structure – Stack (LIFO)**

- Implemented a stack using a Python list to store previous health and repair inventory.
- Uses `append()` to save repair states and `pop()` to undo the most recent repair.
- Clears repair history when the player's turn ends.
- Big-O: O(1) amortized push and O(1) pop.
- Saving a complete repair state takes O(k) because the inventory is copied.

**Algorithm Strategy – Greedy Repair Selection**

- Implemented `choose_kit()` and `smart_repair()` in `repair.py`.
- Selects the repair kit that provides the greatest immediate healing.
- Selects the smaller kit when multiple kits provide equal effective healing.
- Prevents player health from exceeding 100 HP.
- Time complexity: O(k), where k is the number of available repair kits.
- Greedy selection uses O(1) auxiliary space.

**Sockets – TCP Repair and Undo Requests**

- Implemented `SMART_REPAIR` and `UNDO_REPAIR` JSON messages.
- Added corresponding server-side message handlers.
- Added Smart Repair and Undo Repair buttons in `client.py`.
- Implemented broadcasting of updated health, repair inventory, and undo availability.

**Concurrency – Thread Safety**

- Used `threading.Lock()` to protect player health, repair inventory, and repair history.
- Added a broadcast lock to prevent overlapping socket messages.
- Used a thread-safe queue to transfer network updates to the GUI.
- Ensured repair and undo requests are processed safely by concurrent client handlers.

**Files Created/Modified**

- `repair.py`: Repair history stack and greedy repair algorithm.
- `server.py`: Repair handlers, enemy counterattack, and thread synchronization.
- `client.py`: Repair buttons, inventory display, and socket requests.

**Testing**

- Tested greedy repair kit selection.
- Tested health restoration and repair inventory updates.
- Tested multiple repairs and LIFO undo functionality.
- Successfully connected two multiplayer clients.
- Passed Python syntax checks on the original implementation.

**GitHub Commits**

- Data Structure and Algorithm: [eb8c917](https://github.com/878787-wrong/project-spacewar_2/commit/eb8c917)
- Sockets and Concurrency: [9f410b5](https://github.com/878787-wrong/project-spacewar_2/commit/9f410b5)
- Original Documentation: [1db8589](https://github.com/878787-wrong/project-spacewar_2/commit/1db8589)

**Integration Status:** The repair algorithm is available on the
`m3-player-repair-integration` branch. Socket and concurrency
implementations are available on the original `m3-player-repair`
branch. Final server/client integration and multiplayer repair
testing remain pending.