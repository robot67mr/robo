import requests
import time
import socket
import subprocess
import sys

SERVER = "https://hehe--iamrobot67.replit.app/"
CLIENT_NAME = socket.gethostname()

HEADERS = {
    "Content-Type": "application/json"
}

WORKDIR = "C:\\" if sys.platform.startswith("win") else "/"


def execute_command(command):
    """Execute command and return detailed result"""
    try:
        print(f"\n🔥 {CLIENT_NAME} EXECUTING: {command}")

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=WORKDIR
        )

        return {
            "status": "success" if result.returncode == 0 else "error",
            "command": command,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "returncode": result.returncode,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hostname": CLIENT_NAME,
            "platform": sys.platform
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "command": command,
            "message": "Command timed out after 30 seconds",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hostname": CLIENT_NAME,
            "platform": sys.platform
        }

    except Exception as e:
        return {
            "status": "error",
            "command": command,
            "message": str(e),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hostname": CLIENT_NAME,
            "platform": sys.platform
        }


def send_result(result):
    """Send command result back to server"""
    try:
        r = requests.post(
            f"{SERVER}/command_result/{CLIENT_NAME}",
            headers=HEADERS,
            json=result,
            timeout=10
        )
        print(f"📤 Result sent ({r.status_code})")
    except Exception as e:
        print(f"⚠️ Failed to send result: {e}")


print(f"👋 Client started: {CLIENT_NAME}")
print("💚 Pinging server every 5 seconds...")

while True:
    try:
        r = requests.post(
            f"{SERVER}/ping",
            headers=HEADERS,
            json={"client_name": CLIENT_NAME},
            timeout=10
        )

        data = r.json()
        print(f"🌐 [{time.strftime('%H:%M:%S')}] Ping OK")

        if "pending_command" in data:
            cmd = data["pending_command"].strip()

            # ✅ CLEAN EXIT HANDLING
            if cmd.lower() in ("exit", "quit", "stop"):
                print("👋 Exit command received. Shutting down client.")
                break

            # ✅ NORMAL COMMAND EXECUTION
            result = execute_command(cmd)
            send_result(result)

        time.sleep(5)

    except requests.exceptions.RequestException as e:
        print(f"🌐 Network error: {e}")
        time.sleep(5)

    except KeyboardInterrupt:
        print("\n👋 Client stopped by user")
        break

    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        time.sleep(5)
