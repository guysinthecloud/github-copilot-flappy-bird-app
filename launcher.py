#!/usr/bin/env python3
"""
Launcher script for Flappy Bird Web Game
Automatically detects IP, checks port, and runs Flask.
"""
import os
import socket
import subprocess
import sys

def get_local_ip():
    """Get local IP address for network access."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def is_port_in_use(port):
    """Check if port is already in use."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("localhost", port)) == 0

def main():
    print("=" * 53)
    print("      FLAPPY BIRD — WEB EDITION LAUNCHER")
    print("=" * 53)

    ip = get_local_ip()
    port = 5000
    if is_port_in_use(port):
        print(f"⚠️ Port {port} is busy, switching to 5050...")
        port = 5050

    print(f"🌐 Launching at: http://{ip}:{port}")

    env_python = os.path.join(".venv", "bin", "python") if os.name != "nt" else ".venv\\Scripts\\python.exe"
    cmd = [env_python, "app.py"]
    os.environ["FLASK_RUN_PORT"] = str(port)
    subprocess.run(cmd)

if __name__ == "__main__":
    main()
