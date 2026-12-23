"""Time one local check without capturing its output or logging its arguments."""

import subprocess
import sys
import time


def run(command):
    try:
        status = subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        status = 127
    except OSError:
        status = 126
    except KeyboardInterrupt:
        status = 130
    if status < 0:
        status = 128 - status
    return status


def main(args):
    if len(args) < 2 or args[0] != "--":
        print("usage: time_check.py -- command [args ...]", file=sys.stderr)
        return 2
    start = time.monotonic()
    status = run(args[1:])
    elapsed = time.monotonic() - start
    print(f"duration_s={elapsed:.3f} exit={status}", file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
