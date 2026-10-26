#!/bin/bash
# Based on ctfd/ctfd:3.8.8's entrypoint, with the HTTP listener on port 6969.
set -euo pipefail

WORKERS=${WORKERS:-1}
WORKER_CLASS=${WORKER_CLASS:-gevent}
ACCESS_LOG=${ACCESS_LOG:--}
ERROR_LOG=${ERROR_LOG:--}
WORKER_TEMP_DIR=${WORKER_TEMP_DIR:-/dev/shm}
SECRET_KEY=${SECRET_KEY:-}
SKIP_DB_PING=${SKIP_DB_PING:-false}

if [ ! -f .ctfd_secret_key ] && [ -z "$SECRET_KEY" ]; then
    if [ "$WORKERS" -gt 1 ]; then
        echo "[ ERROR ] You are configured to use more than 1 worker."
        echo "[ ERROR ] To do this, you must define the SECRET_KEY environment variable or create a .ctfd_secret_key file."
        echo "[ ERROR ] Exiting..."
        exit 1
    fi
fi

if [[ "$SKIP_DB_PING" == "false" ]]; then
    python ping.py
fi

flask db upgrade

echo "Starting CTFd on port 6969"
exec gunicorn 'CTFd:create_app()' \
    --bind '0.0.0.0:6969' \
    --workers "$WORKERS" \
    --worker-tmp-dir "$WORKER_TEMP_DIR" \
    --worker-class "$WORKER_CLASS" \
    --access-logfile "$ACCESS_LOG" \
    --error-logfile "$ERROR_LOG"
