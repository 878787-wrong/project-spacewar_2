# HOW TO PLAY: Spacewar Multiplayer

A turn-based multiplayer spaceship battle game where 2+ players work together to defeat an enemy spaceship.

---

## Table of Contents
1. [Quick Start](#quick-start)
2. [Game Setup](#game-setup)
3. [Gameplay Rules](#gameplay-rules)
4. [Actions Explained](#actions-explained)
5. [Strategy Tips](#strategy-tips)
6. [Troubleshooting](#troubleshooting)

---

## Quick Start

**You need 3 terminals and 2+ players.**

### Terminal 1: Start the Server
```bash
python server.py
```
Wait for: `[SERVER] Started on 127.0.0.1:9999`

### Terminal 2: Start Player 1
```bash
python client.py
```
When prompted: Enter your name (e.g., `Alice`)
Wait for game to start...

### Terminal 3: Start Player 2
```bash
python client.py
```
When prompted: Enter your name (e.g., `Bob`)
**Game starts automatically!**

---

## Game Setup

### What You'll See

Each player gets a **game window** with:

```
        SPACEWAR MULTIPLAYER
        
Alice: 100 HP
Bob: 100 HP

Enemy Health: 100 HP

🡢 Alice's turn - Choose an action!

[Laser Attack (10 dmg)]  [Missile Attack (20 dmg)]  [Repair (+20 health)]  [Move]

              /\
             /  \
            /____\
```

### Key Information on Screen

| Element | Meaning |
|---------|---------|
| Player names + HP | Current health of all players |
| Enemy Health | Shared enemy's current health (starts at 100) |
| Turn Indicator | Whose turn it is (green = your turn, white = waiting) |
| Action Buttons | Buttons you can click (enabled only on your turn) |
| Ship Graphic | Your spaceship (visual indicator) |

---

## Gameplay Rules

### Turn Order
- **Players take turns in order** (Alice → Bob → Alice → ...)
- When it's your turn, the indicator turns **green** and says **"YOUR TURN - Choose an action!"**
- When it's another player's turn, their name appears in white
- You **cannot** take action when it's not your turn (buttons are disabled)

### Winning
- **Goal:** Reduce the enemy's health to **0 HP**
- **How:** Each player attacks on their turn
- **Winner:** When enemy HP ≤ 0, the game effectively ends
- **Teamwork:** You're working *together* against the enemy (not against each other)

### Real-Time Updates
- When one player attacks, **all players see the update instantly**
- Enemy health syncs across all clients in real-time
- If Alice takes damage, Bob's screen updates immediately

---

## Actions Explained

### 1. **Laser Attack** (10 Damage)
- **Cost:** 1 oil per use
- **Damage:** 10 HP to enemy
- **Best for:** Consistent, efficient attacks
- **Strategy:** High damage-to-oil ratio (10:1)
- **Example:** 10 lasers = 100 damage with 10 oil cost

### 2. **Missile Attack** (20 Damage)
- **Cost:** 3 oil per use
- **Damage:** 20 HP to enemy
- **Best for:** Finishing off low-health enemy or big hits
- **Strategy:** Higher total damage but worse ratio (6.7:1)
- **Example:** 5 missiles = 100 damage with 15 oil cost

### 3. **Repair** (+20 Health)
- **Cost:** 1 turn (your action)
- **Effect:** Heal yourself by 20 HP (capped at 100)
- **Best for:** When you're low on health
- **Strategy:** "Repair when health < 50 to stay alive"
- **Example:** Injured player uses repair to get back to 100 HP

### 4. **Move** (Skip Turn)
- **Cost:** 1 turn (your action)
- **Effect:** End your turn without doing anything
- **Best for:** Waiting for a better opportunity
- **Strategy:** Rarely used (usually better to attack or repair)

---

## Strategy Tips

### Weapon Choice Strategy

**Laser (10 dmg) is better when:**
- Enemy health is high (100-50 HP)
- You want consistent, reliable damage
- You have limited oil
- You want to maximize efficiency

**Missile (20 dmg) is better when:**
- Enemy health is low (under 30 HP)
- You want to finish quickly
- You have extra oil to spend
- You need a big hit

### Greedy Algorithm Strategy
The game uses a **greedy strategy**: **maximize damage per oil cost.**
- Laser: 10 ÷ 1 = **10:1 ratio** ← Best value
- Missile: 20 ÷ 3 = **6.7:1 ratio** ← Worse value

**Smart play:** Use lasers early to get efficient damage, save missiles for finishing.

### Team Coordination (If Playing with Friends)
1. **Take turns attacking** — Each player attacks when it's their turn
2. **Repair when needed** — If a player gets low on health, they should repair
3. **Communicate** — "I'll attack, you repair next turn!"
4. **Same goal** — Everyone wins when enemy dies, everyone loses if someone dies

### Example Game Flow

```
ROUND 1
Alice's turn → Laser Attack → Enemy: 90 HP
Bob's turn   → Laser Attack → Enemy: 80 HP

ROUND 2
Alice's turn → Laser Attack → Enemy: 70 HP
Bob's turn   → Missile Attack → Enemy: 50 HP

ROUND 3
Alice's turn → Missile Attack → Enemy: 30 HP
Bob's turn   → Laser Attack → Enemy: 20 HP

ROUND 4
Alice's turn → Laser Attack → Enemy: 10 HP
Bob's turn   → Laser Attack → Enemy: 0 HP

VICTORY! 🎉
```

---

## Troubleshooting

### "Buttons are disabled / I can't click anything"
**Problem:** It's not your turn yet.
**Solution:** Wait for the turn indicator to show "YOUR TURN" in green.

### "My window closed / I disconnected"
**Problem:** Connection lost to server.
**Solution:** 
1. Make sure server is still running in Terminal 1
2. Restart: `python client.py` and re-enter your name
3. If server crashed, restart it: `python server.py`

### "Enemy health doesn't update"
**Problem:** Client not receiving server updates.
**Solution:**
1. Check that server is running: `python server.py`
2. Check console for error messages
3. Restart the client: close window and run `python client.py` again

### "I connected but game hasn't started"
**Problem:** Waiting for second player.
**Solution:** Start second client in another terminal: `python client.py`

### "Port 9999 is already in use"
**Problem:** Another server is running on that port.
**Solution:**
1. Find and close the other server process
2. Or wait a minute and try again (port may have timed out)
3. Or edit server.py to use a different port (line 11: `PORT = 9999`)

### "Name prompt doesn't appear"
**Problem:** Tkinter GUI not loading.
**Solution:**
1. Make sure Python has tkinter: `python -m tkinter`
2. If that fails, install tkinter (Windows: usually included; Linux: `apt install python3-tk`)

---

## Keyboard & Mouse Controls

| Input | Action |
|-------|--------|
| Click "Laser Attack (10 dmg)" button | Attack with laser (10 damage to enemy) |
| Click "Missile Attack (20 dmg)" button | Attack with missile (20 damage to enemy) |
| Click "Repair (+20 health)" button | Repair yourself (+20 health, max 100) |
| Click "Move" button | Skip your turn |
| Click window X button | Quit the game |

**Note:** Buttons are only enabled when it's your turn.

---

## Game Statistics

| Stat | Value |
|------|-------|
| Starting enemy health | 100 HP |
| Starting player health | 100 HP |
| Max player health | 100 HP |
| Laser damage | 10 HP |
| Missile damage | 20 HP |
| Laser oil cost | 1 |
| Missile oil cost | 3 |
| Repair health gain | +20 HP |
| Server port | 9999 (localhost) |
| Max players | Unlimited (tested with 2) |

---

## Example: Alice vs Bob vs Enemy

### Setup
- **Alice** (Player 1) vs **Bob** (Player 2) vs **Enemy** (100 HP)
- Both players start with 100 HP
- Enemy starts with 100 HP

### Turn-by-Turn Gameplay

```
TURN 1: Alice's turn
  Alice clicks "Laser Attack"
  → Enemy takes 10 damage
  → Enemy health: 100 → 90 HP
  → Bob's window updates to show 90 HP
  
TURN 2: Bob's turn
  Bob clicks "Missile Attack"
  → Enemy takes 20 damage
  → Enemy health: 90 → 70 HP
  → Alice's window updates to show 70 HP

TURN 3: Alice's turn
  Alice clicks "Laser Attack"
  → Enemy health: 70 → 60 HP

TURN 4: Bob's turn
  Bob clicks "Laser Attack"
  → Enemy health: 60 → 50 HP

... (more turns)

TURN 15: Alice's turn
  Alice clicks "Laser Attack"
  → Enemy health: 10 → 0 HP
  → ENEMY DEFEATED!
  → Game Over ✓
```

---

## Advanced: How the Game Works (Behind the Scenes)

### Server
- Manages the **shared game state** (enemy health, turn order, player info)
- Runs on `127.0.0.1:9999`
- Receives attacks from players
- Broadcasts new state to all players

### Client
- Shows the **game GUI** (Tkinter window)
- Sends your actions to the server
- Receives updates and displays them
- One per player

### Turn Queue
- Uses a **deque** (double-ended queue) for fair turn order
- When you join: added to end of queue
- When your turn ends: removed from front, added to back
- **Result:** Perfect turn order: Player 1 → Player 2 → Player 1 → ...

### Algorithm
- Uses **greedy strategy** to pick attacks
- Laser (10:1 ratio) is more efficient than Missile (6.7:1 ratio)
- Server validates weapon choice and applies correct damage

---

## Tips for Success

✅ **DO:**
- Coordinate with other players
- Use lasers early for efficiency
- Repair when health < 50 HP
- Watch the turn indicator
- Be patient waiting for your turn

❌ **DON'T:**
- Click buttons when it's not your turn (they're disabled anyway)
- Close the server while playing
- Try to attack on someone else's turn
- Forget to watch the enemy health

---

## Questions?

**If the game crashes:** Check that both server and client are running and both windows are open.

**If you're unsure about an action:** Buttons are labeled clearly—hover over them to see what they do.

**If you want to restart:** Close all windows and start over (Terminal 1: `python server.py`, then Terminal 2 & 3: `python client.py`).

---

**Have fun playing Spacewar! 🚀**
