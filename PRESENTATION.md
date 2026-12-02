# Milestone 3 Presentation Outline (8-10 minutes)

## 1. The Team (1 min)
"Spacewar is Himson's slice—I'm building the entire multiplayer networking layer, including the server, client GUI, and all the concurrent game logic."

## 2. The Product (30 sec)
"This is a turn-based spaceship battle game. Two or more players connect to a central server and take turns attacking a shared enemy. The goal is to reduce the enemy's health to zero."

## 3. Technical Implementation (6-7 min) — SPEND MOST TIME HERE

### A. Data Structure: Turn Queue (1.5 min)
**Show:** `server.py` lines 29–33 and 85–86
```python
self.turn_queue = deque()
self.turn_queue.append(player_id)      # O(1)
current = self.turn_queue[0]           # O(1)
self.turn_queue.popleft()              # O(1)
```
**Explain:**
- Uses `collections.deque` for fair turn order
- When a player joins, they're added to the queue
- When their turn ends, we remove them from the front
- If the game continues, they go to the back of the queue
- **Big-O: O(1)** for all operations—that's why we use deque instead of a list (which would be O(n) for pop(0))
- Prevents simultaneous attacks; ensures fair turn order

### B. Algorithm: Greedy Weapon Selection (1.5 min)
**Show:** `server.py` lines 142–158
```python
if weapon == "laser":
    damage = 10
    oil_cost = 1  # ratio 10:1
elif weapon == "missile":
    damage = 20
    oil_cost = 3  # ratio 6.7:1
```
**Explain:**
- Greedy algorithm: maximize damage per oil cost
- Laser: 10 damage, 1 oil (ratio 10:1) — better efficiency
- Missile: 20 damage, 3 oil (ratio 6.7:1) — higher total damage but wasteful
- **Big-O: O(w)** where w = weapon count (2–5 typically)
  - For each attack, we check weapon type: constant time per weapon
  - In practice: **O(1)** because weapon count is bounded by game design
- Real-world example: If you have 10 turns to win and 20 total oil, greedy picks laser (10×10=100 damage) over missiles (3×20=60 damage)

### C. Networking: Sockets (1.5 min)
**Show:** `server.py` lines 1–10 (server listening) and `client.py` lines 125–141 (client connect)

**Server:**
- Listens on `127.0.0.1:9999` using TCP sockets
- Accepts multiple clients in a loop

**Client:**
- Connects to server
- Sends JSON messages: `{"type": "ATTACK", "weapon": "laser"}`
- Receives state broadcasts: `{"type": "STATE", "players": {...}, "enemy_health": 70, ...}`

**Protocol:**
```
Client → Server: {"type": "ATTACK", "weapon": "laser"}
Server → Clients: {"type": "STATE", "players": {1: {...}, 2: {...}}, ...}
```
- Why JSON? Human-readable, easy to parse, language-agnostic
- Why TCP? Reliable, ordered delivery of turn data

### D. Concurrency: Threading (1.5 min)
**Show:** `server.py` lines 215–227 (run loop) and `handle_client()` signature

**Server-side:**
```python
# Main thread loop
while True:
    client_socket, addr = self.server.accept()
    client_thread = threading.Thread(target=self.handle_client, args=(...), daemon=True)
    client_thread.start()
```
- Main thread accepts connections
- Each connection gets its own thread to run `handle_client()`
- **Why?** Network I/O blocks; threads let other clients' I/O happen simultaneously
- Shared state (turn queue, enemy health) protected by `self.lock` to prevent race conditions

**Client-side:** (`client.py` lines 60–65)
```python
connect_thread = threading.Thread(target=self._connect_to_server, daemon=True)
connect_thread.start()
```
- Receive thread polls server messages without freezing the UI
- Main Tkinter thread stays responsive
- Thread-safe queue transfers updates

## 4. Live Demonstration (1–2 min)

**Setup:**
1. Terminal 1: `python server.py` → "Started on 127.0.0.1:9999"
2. Terminal 2: `python client.py` → "Enter player name: Alice" → Waits
3. Terminal 3: `python client.py` → "Enter player name: Bob" → Game starts

**Demo:**
- Show both clients display the same game state
- Alice clicks "Laser Attack" → server processes, both clients see "Enemy HP: 90"
- Bob clicks "Missile Attack" → both see "Enemy HP: 70"
- Highlight turn indicator: "Alice's turn" (green) → "Bob's turn" (green)
- Show simultaneous responsiveness: no lag, both clients in sync

**Key talking points:**
- "Notice both clients always show the same enemy health—the server is the source of truth"
- "The turn queue ensures Alice and Bob alternate—no simultaneous actions"
- "Even though both clients send messages at different times, the threading handles it seamlessly"

## 5. Reflection & Closing (30 sec)

**What went well:**
- Threading handles multiple clients without blocking
- Deque's O(1) operations scale if we add more players later
- JSON protocol is flexible for future features (new weapons, new actions)

**What we'd do differently:**
- Could add lobbies (waiting room before game starts)
- Could use asyncio instead of threading for even better scalability
- Could add per-player oil pool (tracking individual resources)

**What we're proud of:**
- Full multiplayer game that works reliably
- Clean separation of concerns: server state, client UI, protocol
- Threading + locks that prevent race conditions
- Simple but effective greedy algorithm

---

## Presentation Tips

1. **Know your code:** TA will ask you to explain the threading, the queue, the algorithm. Be ready to show specific lines and explain them.

2. **Talk about design first:** Before showing code, explain *why* you chose deque (O(1)), *why* greedy makes sense (maximize efficiency), *why* threading (I/O blocking).

3. **Big-O matters:** Explicitly state O(1) for the queue and O(w) for the algorithm. TA checks for this.

4. **Demo is proof:** If the demo works (2 clients, taking turns, attacking enemy), that proves sockets + concurrency work. Don't overthink it.

5. **Answer questions confidently:** If TA asks "What happens if 3 players connect?", answer: "The turn queue would have [1, 2, 3]. After player 1's turn, we popleft and append: [2, 3, 1]. It scales linearly with the queue."

---

## Quick Facts to Memorize

- **Port:** 9999
- **Protocol:** JSON over TCP
- **Turn queue:** `collections.deque`, O(1) append/popleft
- **Greedy ratio:** Laser 10:1, Missile 6.7:1
- **Weapon count:** 2 (laser, missile) → weapon loop is O(2) = O(1)
- **Threading:** 1 thread per client, main thread accepts connections, `threading.Lock()` protects shared state
- **Test result:** 2 clients, simultaneous attacks, enemy health correctly updated

---

## Git Commits to Reference

| What | Commit |
|------|--------|
| Turn queue (deque) + greedy algorithm | 055d16a |
| Sockets (server + client) + concurrency (threading) | 3d6429b |
| Design documentation | f8a3efe |

If TA asks to verify the code:
- Show `git log --oneline -4`
- Show `git show 055d16a` (turn queue + greedy)
- Show `git show 3d6429b` (sockets + threading)
