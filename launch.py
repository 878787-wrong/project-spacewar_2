"""Run an automatic two-player multiplayer demo."""

import json
import queue
import socket
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from pathlib import Path

from server import HOST, PORT


def start_server():
    server = subprocess.Popen(
        [sys.executable, "-u", "-c", "from server import GameServer; GameServer(exclusive=True).run()"],
        cwd=Path(__file__).parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    lines = queue.Queue()

    def read_output():
        for line in server.stdout:
            lines.put(line)
        lines.put(None)

    threading.Thread(target=read_output, daemon=True).start()
    output = []
    try:
        deadline = time.monotonic() + 5
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Server did not start within 5 seconds.")
            try:
                line = lines.get(timeout=remaining)
            except queue.Empty:
                raise TimeoutError("Server did not start within 5 seconds.") from None
            if line is None:
                raise RuntimeError("Server failed to start:\n" + "".join(output))
            output.append(line)
            if line.startswith("[SERVER] Started on "):
                return server
    except (TimeoutError, RuntimeError, KeyboardInterrupt):
        server.terminate()
        server.wait()
        raise


def receive_state(reader):
    line = reader.readline()
    if not line:
        raise RuntimeError("Server closed the connection unexpectedly.")
    state = json.loads(line)
    if state.get("type") != "STATE":
        raise RuntimeError("Received an unexpected message from the server.")
    return state


def run_demo():
    server = start_server()
    try:
        with ExitStack() as stack:
            players = []
            for name in ("Alice", "Bob"):
                connection = stack.enter_context(socket.create_connection((HOST, PORT), timeout=5))
                reader = stack.enter_context(connection.makefile("r", encoding="utf-8"))
                connection.sendall((json.dumps({"type": "JOIN", "name": name}) + "\n").encode())
                players.append((connection, reader))
                print(f"{name} connected.", flush=True)
                if len(players) == 1:
                    receive_state(reader)

            states = [receive_state(reader) for _, reader in players]
            if states[0] != states[1] or len(states[0]["players"]) != 2:
                raise RuntimeError("Players did not receive the same starting state.")

            state = states[0]
            print(f"Battle started! Enemy health: {state['enemy_health']}", flush=True)
            while state["enemy_health"] > 0:
                turn = str(state["current_turn"])
                player = state["players"][turn]
                player_index = ("Alice", "Bob").index(player["name"])
                time.sleep(0.6)
                action = {"type": "ATTACK", "weapon": "missile"}
                players[player_index][0].sendall((json.dumps(action) + "\n").encode())
                states = [receive_state(reader) for _, reader in players]
                if states[0] != states[1] or states[0]["enemy_health"] >= state["enemy_health"]:
                    raise RuntimeError("Attack did not produce a synchronized game update.")
                state = states[0]
                print(f"{player['name']} fired a missile. Enemy health: {state['enemy_health']}", flush=True)

            print("Enemy defeated! Demo complete.", flush=True)
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    try:
        run_demo()
    except (OSError, RuntimeError, TimeoutError, json.JSONDecodeError) as error:
        print(f"Demo failed: {error}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDemo stopped.")
