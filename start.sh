#!/usr/bin/env bash
# Serves the driver on this computer only and opens it in Chrome.
PORT="${PORT:-8820}"
(sleep 1; google-chrome "http://localhost:$PORT" >/dev/null 2>&1) &
exec "$(dirname "$(readlink -f "$0")")/ak820" serve --port "$PORT"
