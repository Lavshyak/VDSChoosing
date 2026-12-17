#!/usr/bin/env python3
"""SSH helper for the isolated container: connects via HTTP CONNECT proxy.

Usage:
    SSH_PASS='...' python3 tools/ssh_run.py 'id; uname -a'
    SSH_KEY=/path/to/private_key python3 tools/ssh_run.py 'id; uname -a'
    echo 'script' | SSH_PASS='...' python3 tools/ssh_run.py

Secrets are intentionally NOT stored in the repository.
"""
import os
import socket
import sys
import time

import paramiko

HOST = os.environ.get("SSH_HOST", "[ДАННЫЕ УДАЛЕНЫ]")
PORT = int(os.environ.get("SSH_PORT", "22"))
USER = os.environ.get("SSH_USER", "root")
PASS = os.environ.get("SSH_PASS", "")
KEY = os.environ.get("SSH_KEY", "")
PROXY = (os.environ.get("SSH_PROXY_HOST", "[ДАННЫЕ УДАЛЕНЫ]"),
         int(os.environ.get("SSH_PROXY_PORT", "3128")))


def connect_via_proxy(host, port, timeout=30):
    s = socket.create_connection(PROXY, timeout)
    req = f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n".encode()
    s.sendall(req)
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = s.recv(4096)
        if not chunk:
            raise RuntimeError("proxy closed")
        buf += chunk
    head, _ = buf.split(b"\r\n\r\n", 1)
    if b" 200 " not in head.split(b"\r\n")[0]:
        raise RuntimeError("proxy error: " + head.decode(errors="replace"))
    return s


def main():
    if not PASS and not KEY:
        sys.stderr.write("SSH_PASS or SSH_KEY env var is required\n")
        sys.exit(2)
    cmd = sys.stdin.read() if len(sys.argv) < 2 else " ".join(sys.argv[1:])
    sock = connect_via_proxy(HOST, PORT)
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    if KEY:
        c.connect(HOST, port=PORT, username=USER, key_filename=KEY, sock=sock,
                  allow_agent=False, look_for_keys=False,
                  timeout=30, banner_timeout=30, auth_timeout=30)
    else:
        c.connect(HOST, port=PORT, username=USER, password=PASS, sock=sock,
                  allow_agent=False, look_for_keys=False,
                  timeout=30, banner_timeout=30, auth_timeout=30)
    chan = c.get_transport().open_session()
    chan.settimeout(300)
    chan.exec_command(cmd)
    out = b""
    err = b""
    while True:
        if chan.recv_ready():
            out += chan.recv(65536)
        if chan.recv_stderr_ready():
            err += chan.recv_stderr(65536)
        if chan.exit_status_ready():
            while chan.recv_ready():
                out += chan.recv(65536)
            while chan.recv_stderr_ready():
                err += chan.recv_stderr(65536)
            break
        if not chan.recv_ready() and not chan.recv_stderr_ready():
            time.sleep(0.02)
    status = chan.recv_exit_status()
    sys.stdout.buffer.write(out)
    if err:
        sys.stderr.buffer.write(err)
    c.close()
    sys.exit(status)


if __name__ == "__main__":
    main()
