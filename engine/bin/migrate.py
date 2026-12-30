"""Migrate job without a shell: waits for the database port, then migrates.

Replaces the chart's `sh -c "until (nc -vz $DATABASE_HOST $DATABASE_PORT); do
...; done; python manage.py migrate"`.
"""

import os
import sys
import socket
import time

host = os.environ["DATABASE_HOST"]
port = int(os.environ["DATABASE_PORT"])
while True:
    try:
        socket.create_connection((host, port), timeout=3).close()
        break
    except OSError:
        print(f"waiting for database at {host}:{port}", flush=True)
        time.sleep(1)

os.execv(sys.executable, [sys.executable, "manage.py", "migrate"])
