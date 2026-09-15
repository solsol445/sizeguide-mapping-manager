#!/bin/sh
set -e
mkdir -p /app/xlsx/in /app/xlsx/out/html /app/log
exec gunicorn -b "0.0.0.0:${PORT:-2520}" --timeout 300 --workers 2 app:app
