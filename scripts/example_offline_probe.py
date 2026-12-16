#!/usr/bin/env python3
"""Run inside the example container. Fail if it could reach the UCI archive."""

from __future__ import annotations

import os
import socket
import sys

if os.environ.get("NO_COLOR") != "1":
    raise SystemExit("NO_COLOR is unset")
if sys.stdout.isatty():
    raise SystemExit("stdout is a TTY")

sock = socket.socket()
sock.settimeout(5)
try:
    sock.connect(("archive.ics.uci.edu", 443))
except OSError:
    sys.exit(0)
raise SystemExit("archive.ics.uci.edu is reachable")
