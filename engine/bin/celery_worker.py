"""Starts the celery worker without a shell.

Same behaviour as celery_with_exporter.sh, which the chart runs today: the
image is moving to one without a shell, so the chart calls this file instead
(`python bin/celery_worker.py`). The process becomes celery itself (execvp), so
signals from Kubernetes reach it directly.
"""

import os
import subprocess
import sys
import threading
import time

REQUIRED = ("CELERY_WORKER_QUEUE", "CELERY_WORKER_CONCURRENCY", "CELERY_WORKER_MAX_TASKS_PER_CHILD")
FLAGS = {
    "CELERY_WORKER_BEAT_ENABLED": "--beat",
    "CELERY_WORKER_WITHOUT_MINGLE": "--without-mingle",
    "CELERY_WORKER_WITHOUT_GOSSIP": "--without-gossip",
    "CELERY_WORKER_WITHOUT_HEARTBEAT": "--without-heartbeat",
}


def build_args(env):
    for name in REQUIRED:
        if not env.get(name):
            raise SystemExit(f"{name} is not set")
    args = [
        "celery",
        "--quiet",
        "-A",
        "engine",
        "worker",
        f"--concurrency={env['CELERY_WORKER_CONCURRENCY']}",
        f"--max-tasks-per-child={env['CELERY_WORKER_MAX_TASKS_PER_CHILD']}",
        "-Q",
        env["CELERY_WORKER_QUEUE"],
    ]
    args += [flag for name, flag in FLAGS.items() if env.get(name) == "True"]
    args += ["-l", "debug" if env.get("CELERY_WORKER_DEBUG_LOGS") == "True" else "info"]
    return args


def seconds(value):
    """Parses a sleep(1) duration: a number with an optional s, m, h or d suffix."""
    units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    if value[-1] in units:
        return float(value[:-1]) * units[value[-1]]
    return float(value)


def shutdown_after(seconds):
    time.sleep(seconds)
    subprocess.call(["celery", "-A", "engine", "control", "shutdown"])


def main():
    args = build_args(os.environ)
    interval = os.environ.get("CELERY_WORKER_SHUTDOWN_INTERVAL")
    if interval:
        # The shell script backgrounded a `sleep && celery control shutdown`.
        # That needs a process that outlives the exec, so here the worker runs
        # as a child instead and this process waits for it.
        threading.Thread(target=shutdown_after, args=(seconds(interval),), daemon=True).start()
        sys.exit(subprocess.call(args))
    os.execvp(args[0], args)


if __name__ == "__main__":
    main()
