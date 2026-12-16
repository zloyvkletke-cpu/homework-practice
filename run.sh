#!/usr/bin/env bash
PYTHON=python
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON=python3
fi
exec "$PYTHON" -m src.main "$@"
