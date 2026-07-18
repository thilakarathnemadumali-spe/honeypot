"""
Simple Python Honeypot - no VM, no Linux, no Docker needed.
Runs directly on Windows, Mac, or Linux with just Python installed.
 
WHAT THIS DOES:
Listens on a fake "SSH-like" port and logs every connection attempt -
who connected (IP), when, and what they sent. Real attackers/scanners
on the internet probe random ports constantly; this catches and logs them.
 
HOW TO RUN:
1. Install Python (python.org) if you don't have it.
2. Save this file as honeypot.py
3. Run:  python honeypot.py
4. Leave it running. Check honeypot_log.txt for results.
 
IMPORTANT SAFETY NOTES:
- Run this on a spare/test machine or a cheap VPS if possible - not your
  main personal laptop with sensitive files, since you're intentionally
  inviting connections.
- If running on your home network, you'd need to configure port forwarding
  on your router for real internet traffic to reach it. For a portfolio
  project, it's safer and enough to run this on a $4-6/month VPS
  (Hetzner, Contabo, DigitalOcean) - you don't need to know Linux deeply,
  just enough to run one command to start Python, which this guide covers.
"""
 
import socket
import threading
import datetime
 
HOST = "0.0.0.0"      # listen on all network interfaces
PORT = 2222            # fake SSH-like port (real SSH is 22)
LOG_FILE = "honeypot_log.txt"
 
def log_event(message):
    timestamp = datetime.datetime.now().isoformat()
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
 
def handle_connection(conn, addr):
    ip, port = addr
    log_event(f"Connection from {ip}:{port}")
    try:
        conn.sendall(b"SSH-2.0-OpenSSH_8.2p1\r\n")  # fake banner, looks like a real SSH server
        conn.settimeout(5)
        data = conn.recv(1024)
        if data:
            # Log whatever the connecting client sent (often credentials, scan payloads, etc.)
            safe_data = data.decode(errors="replace").strip()
            log_event(f"  Data received from {ip}: {safe_data}")
    except socket.timeout:
        log_event(f"  No data sent by {ip} (likely a port scanner)")
    except Exception as e:
        log_event(f"  Error handling {ip}: {e}")
    finally:
        conn.close()
 
def main():
    log_event(f"Honeypot starting on port {PORT}...")
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(20)
    log_event("Listening for connections. Press Ctrl+C to stop.")
 
    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_connection, args=(conn, addr))
            thread.daemon = True
            thread.start()
    except KeyboardInterrupt:
        log_event("Honeypot stopped by user.")
    finally:
        server.close()
 
if __name__ == "__main__":
    main()
