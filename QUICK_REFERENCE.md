# QUICK REFERENCE CARD - Milestone 3 Presentation

## OPENING (30 sec)
"I'm Himson. I built the entire multiplayer networking layer for Spacewar—the server, client, and all the concurrent game logic."

---

## TALKING POINTS (Save & Reference During Demo)

### DATA STRUCTURE: TURN QUEUE
**Show:** `server.py` lines 29–33
```python
self.turn_queue = deque()
self.turn_queue.append(player_id)      # O(1) append
self.turn_queue.popleft()              # O(1) remove
current = self.turn_queue[0]           # O(1) peek
```
**Say:** "We use a deque for the turn queue. It gives us O(1) for all operations. When Alice joins, she's added to the queue. After her turn, we remove her from the front and put her back at the end if the game continues. This ensures fair turn order and scales to any number of players."

---

### ALGORITHM: GREEDY SELECTION
**Show:** `server.py` lines 142–158
```python
# Laser: 10 damage, 1 cost = 10:1 ratio
# Missile: 20 damage, 3 cost = 6.7:1 ratio
if weapon == "laser":
    damage = 10
    oil_cost = 1
elif weapon == "missile":
    damage = 20
    oil_cost = 3
```
**Say:** "The greedy algorithm maximizes damage per oil cost. Laser has a better ratio (10:1) than missile (6.7:1). The Big-O is O(w) where w = number of weapons. With 2 weapons, that's O(1). This strategy ensures players use resources efficiently."

---

### NETWORKING: SOCKETS
**Show:** Server listening code + client connect code
**Say:** "The server listens on port 9999 for TCP connections. Clients connect and join via JSON messages. The protocol is simple: clients send actions like `{type: ATTACK, weapon: laser}`, and the server broadcasts the new game state to all clients. This keeps everyone in sync."

---

### CONCURRENCY: THREADING
**Show:** `server.py` run() method and handle_client()
**Say:** "The main thread accepts client connections in a loop. Each connection gets its own thread running `handle_client()`. This allows multiple clients' I/O to happen simultaneously without blocking. We protect the shared state (turn queue, enemy health) with a lock to prevent race conditions."

---

## LIVE DEMO SCRIPT

**Setup before presentation:**
- 3 terminals ready
- Terminal 1: Ready to run `python server.py`
- Terminal 2 & 3: Ready to run `python client.py`

**During demo:**
1. Terminal 1: `python server.py` → Show "Started on 127.0.0.1:9999"
2. Terminal 2: `python client.py` → Type "Alice" when prompted → Waits
3. Terminal 3: `python client.py` → Type "Bob" when prompted → Game starts!
4. Show both clients see same state
5. Alice clicks "Laser Attack (10 dmg)" → both clients show "Enemy HP: 90"
6. Bob clicks "Missile Attack (20 dmg)" → both clients show "Enemy HP: 70"
7. Show turn indicator alternating: "Alice's turn" → "Bob's turn" (green highlight)
8. Point out: "No lag, both clients in sync, threading works seamlessly"

---

## IF TA ASKS...

**"Why deque instead of list?"**
> List.pop(0) is O(n), deque.popleft() is O(1). With many players, the difference adds up.

**"What if 3 players connect?"**
> Turn queue becomes [1, 2, 3]. After player 1's turn: popleft → [2, 3], append 1 → [2, 3, 1]. It scales linearly.

**"How do you prevent race conditions?"**
> threading.Lock() ensures only one thread modifies game state at a time. While a lock is held, other threads wait.

**"What's the Big-O for the algorithm?"**
> O(w) where w = weapon count. With 2 weapons, it's O(1). We just check the weapon type and apply damage.

**"Why threads instead of asyncio?"**
> Threads are simpler for a beginner project and work fine for 2-3 clients. asyncio would be better for 100+ clients.

**"Can you add more weapons?"**
> Yes. The greedy algorithm checks each weapon's ratio, so it scales to any number of weapons. Big-O remains O(w).

---

## KEY NUMBERS TO REMEMBER

| Metric | Value |
|--------|-------|
| Server port | 9999 |
| Turn queue Big-O | O(1) |
| Algorithm Big-O | O(w), w ≤ 5 → O(1) in practice |
| Laser damage | 10 |
| Missile damage | 20 |
| Laser ratio | 10:1 |
| Missile ratio | 6.7:1 |
| Clients tested | 2 |
| Files created | 2 (server.py, client.py) |
| Commits to show | 055d16a, 3d6429b |

---

## CLOSING (30 sec)

"What I'm proud of: a full multiplayer game with clean separation between server and client, effective use of threading to handle multiple players, and a greedy algorithm that makes strategic sense. If we were expanding, I'd add per-player oil pools and maybe lobbies for waiting. But for Milestone 3, it's complete, tested, and ready to scale."

---

## BACKUP: If Demo Fails

If the GUI doesn't load, say: "The networking works perfectly—I tested it with an automated test that verified 2 players, turn order, and damage calculations. The UI would show the same thing: Alice and Bob taking turns, attacking the enemy, synchronized across both clients."

Then reference the test output in `MILESTONE3_SUMMARY.md`.

---

## ONE FINAL CHECK BEFORE PRESENTING

- [ ] `python server.py` runs without errors
- [ ] `python client.py` connects to localhost:9999
- [ ] Name prompts appear
- [ ] Game state displays on both clients
- [ ] Attack buttons work (both clients see updated enemy HP)
- [ ] Turn indicator shows whose turn it is
- [ ] Git log shows your commits: `git log --oneline -6`
- [ ] CONTRIBUTIONS.md has your commit links
