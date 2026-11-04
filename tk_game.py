"""Tkinter framework for the spaceship game loop.

Structure:
  - Game.update(dt)  -> change game state (teammates add logic here)
  - Game.draw()      -> render state onto the canvas
  - Game.tick()      -> fixed-rate loop driven by root.after()
"""
import argparse
import time
import tkinter as tk

from main import Player, load_game, save_game

WIDTH, HEIGHT = 640, 480
FPS = 60
FRAME_MS = 1000 // FPS
SHIP_SPEED = 250  # pixels per second


class Game:
    def __init__(self, root, player, save_file):
        self.root = root
        self.player = player
        self.save_file = save_file

        root.title("Spaceship Game")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
        self.canvas.pack()

        self.keys = set()
        self.running = True
        self.paused = False
        self.last_time = time.perf_counter()

        self.ship_x = WIDTH / 2
        self.ship_y = HEIGHT - 60

        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
        root.protocol("WM_DELETE_WINDOW", self.quit)

    # ---- input ----
    def on_key_press(self, event):
        key = event.keysym.lower()
        self.keys.add(key)
        if key == "p":
            self.paused = not self.paused
        elif key == "r":
            self.player.repair()
        elif key == "s":
            save_game(self.player, self.save_file)
        elif key == "escape":
            self.quit()

    def on_key_release(self, event):
        self.keys.discard(event.keysym.lower())

    # ---- loop ----
    def start(self):
        self.last_time = time.perf_counter()
        self.tick()

    def tick(self):
        if not self.running:
            return
        now = time.perf_counter()
        dt = now - self.last_time
        self.last_time = now

        if not self.paused:
            self.update(dt)
        self.draw()

        self.root.after(FRAME_MS, self.tick)

    def update(self, dt):
        dx = (("right" in self.keys) - ("left" in self.keys)) * SHIP_SPEED * dt
        dy = (("down" in self.keys) - ("up" in self.keys)) * SHIP_SPEED * dt
        self.ship_x = min(max(self.ship_x + dx, 15), WIDTH - 15)
        self.ship_y = min(max(self.ship_y + dy, 15), HEIGHT - 15)

    def draw(self):
        c = self.canvas
        c.delete("all")

        x, y = self.ship_x, self.ship_y
        c.create_polygon(x, y - 15, x - 12, y + 12, x + 12, y + 12,
                         fill="cyan", outline="white")

        p = self.player
        c.create_text(10, 10, anchor="nw", fill="white",
                      text=f"{p.name} | Health: {p.health} | Oil: {p.oil} | {p.location}")
        c.create_text(10, HEIGHT - 10, anchor="sw", fill="gray",
                      text="Arrows: move  R: repair  S: save  P: pause  Esc: quit")
        if self.paused:
            c.create_text(WIDTH / 2, HEIGHT / 2, fill="yellow",
                          font=("Arial", 28), text="PAUSED")

    def quit(self):
        self.running = False
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="Player")
    parser.add_argument("--file", default="save.json")
    args = parser.parse_args()

    player = load_game(args.file) or Player(args.name)
    root = tk.Tk()
    Game(root, player, args.file).start()
    root.mainloop()


if __name__ == "__main__":
    main()
