#!/usr/bin/env python3
"""
Flappy Bird Web Game - Flask + SocketIO (improved start/reset handling)
"""
from flask import Flask, render_template
from flask_socketio import SocketIO
import random, time
from config import HOST, PORT

app = Flask(__name__)
app.config['SECRET_KEY'] = 'flappy-bird-secret'
# use threading for local dev
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# default config values
CANVAS_W = 400
CANVAS_H = 600
PIPE_GAP = 150
PIPE_WIDTH = 60
SCROLL_SPEED = 3.0

def make_initial_state():
    """Return a fresh initial game state (server authoritative)."""
    return {
        "y": CANVAS_H // 2,
        "vel": 0,
        "pipes": [],
        "score": 0,
        "running": False,
        "canvas": {"w": CANVAS_W, "h": CANVAS_H}
    }

game_state = make_initial_state()

@app.route("/")
def index():
    return render_template("index.html")

@socketio.on("connect")
def on_connect():
    # send current state so client can render waiting overlay
    socketio.emit("state", game_state)

@socketio.on("start")
def on_start(data):
    """Start game (called by client to begin). Resets and starts."""
    global game_state
    game_state = make_initial_state()
    # spawn couple of pipes to start
    spawn_pipe()
    spawn_pipe()
    game_state["running"] = True
    socketio.emit("state", game_state)

@socketio.on("reset")
def on_reset(data):
    global game_state
    game_state = make_initial_state()
    socketio.emit("state", game_state)

@socketio.on("flap")
def on_flap(data):
    # server authoritative flap logic
    if not game_state["running"]:
        # if not running, start the game on flap
        game_state["running"] = True
        # create initial pipes
        spawn_pipe()
        spawn_pipe()
    game_state["vel"] = -9  # stronger flap

def spawn_pipe():
    center = random.randint(120, CANVAS_H - 120)
    top = center - PIPE_GAP//2
    bottom = center + PIPE_GAP//2
    game_state["pipes"].append({"x": CANVAS_W, "top": top, "bottom": bottom, "passed": False})

def update_state(dt):
    """Advance the game by dt seconds."""
    if not game_state["running"]:
        return
    # physics
    game_state["vel"] += 0.5 * dt * 60
    game_state["y"] += game_state["vel"] * dt * 60

    # move pipes
    for p in game_state["pipes"]:
        p["x"] -= SCROLL_SPEED * dt * 60

    # score and remove off-screen
    new_pipes = []
    for p in game_state["pipes"]:
        if (not p["passed"]) and (p["x"] + PIPE_WIDTH < 80):  # bird x ~80
            p["passed"] = True
            game_state["score"] += 1
        if p["x"] > -PIPE_WIDTH:
            new_pipes.append(p)
    game_state["pipes"] = new_pipes

    # spawn if needed
    if not game_state["pipes"] or game_state["pipes"][-1]["x"] < CANVAS_W - 200:
        spawn_pipe()

    # collisions: floor/ceiling
    if game_state["y"] - 15 <= 0 or game_state["y"] + 15 >= CANVAS_H - 40:
        game_state["running"] = False

    # collisions: pipes (approx)
    for p in game_state["pipes"]:
        bx = 80; by = game_state["y"]; r = 15
        if (bx + r > p["x"]) and (bx - r < p["x"] + PIPE_WIDTH):
            if by - r < p["top"] or by + r > p["bottom"]:
                game_state["running"] = False
                break

# background loop
def game_loop():
    last = time.time()
    while True:
        now = time.time()
        dt = now - last
        last = now
        update_state(dt)
        socketio.emit("state", game_state)
        socketio.sleep(1/40.0)  # 40 FPS-ish

socketio.start_background_task(game_loop)

if __name__ == "__main__":
    print(f"Starting server on {HOST}:{PORT}")
    socketio.run(app, host=HOST, port=PORT, debug=True)
