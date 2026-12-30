"""Liveness probe of the celery worker without a shell.

Replaces `bash -c "celery -A engine inspect ping -d celery@$HOSTNAME"`: an exec
probe does not expand variables, so the hostname is read here.
"""

import os
import socket
import sys

host = os.environ.get("HOSTNAME") or socket.gethostname()
args = ["celery", "-A", "engine", "inspect", "ping", "-d", f"celery@{host}"]
os.execvp(args[0], args)
