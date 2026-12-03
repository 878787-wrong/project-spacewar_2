# Milestone 3: Running the Multiplayer Game

## Quick Start

**Automatic demo (one terminal):**
```bash
python launch.py
```
This starts the server, connects two simulated players, and plays a battle
in the terminal. The demo stops its server when it finishes. Port 9999 must
be free.

**Manual play:**

**Terminal 1 (Server):**
```bash
python server.py
```
Output: `[SERVER] Started on 127.0.0.1:9999`

**Terminal 2 (Client 1):**
```bash
python client.py
```
Prompts for name, connects to server.

**Terminal 3 (Client 2):**
```bash
python client.py
```
Prompts for name, connects. Game starts automatically.

## How to Play

1. **Players take turns** (shown in green highlight)
2. **Active player chooses an action:**
   - **Laser Attack**: 10 damage, 1 oil cost
   - **Missile Attack**: 20 damage, 3 oil cost
   - **Repair**: +20 health (capped at 100)
   - **Move**: Skip turn
3. **Goal**: Reduce enemy health to 0
4. **Display shows:**
   - Current player names and health
   - Enemy health
   - Whose turn it is
   - Action buttons (enabled only on your turn)

## Technical Stack

- **Server**: Python sockets, threading, `collections.deque`
- **Client**: Python Tkinter GUI, socket I/O thread
- **Protocol**: JSON messages over TCP
- **Port**: 9999

## Files

| File | Purpose |
|------|---------|
| `server.py` | Multiplayer server with turn queue & threading |
| `client.py` | Tkinter GUI client |
| `design.md` | Architecture & Big-O analysis |

## For the TA

**To verify:**
1. Start server
2. Connect 2 clients (names: "Alice", "Bob")
3. Watch turn order alternate
4. Attacks reduce enemy health (laser -10, missile -20)
5. Both clients see same game state in real-time

**Big-O Analysis:**
- Turn queue: O(1) append/popleft
- Greedy algorithm: O(w) where w = weapons (typically 2-5, so O(1))
- Threading overhead: minimal; Lock is held only during state update (< 1ms)

**Commits:**
- Data structure & algorithm: 055d16a
- Sockets & concurrency: 3d6429b
