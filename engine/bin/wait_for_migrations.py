"""Init container without a shell: waits until the database has every migration.

Replaces `sh -c "until (python manage.py migrate --check); do ...; sleep 2; done"`.
"""

import subprocess
import sys
import time

while subprocess.call([sys.executable, "manage.py", "migrate", "--check"]) != 0:
    print("Waiting for database migrations", flush=True)
    time.sleep(2)
