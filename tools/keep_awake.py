"""Run a command and keep the PC from going to sleep while it runs.

Used by the long painting bats. The screen can still turn off. Nothing in the
Windows settings is changed: the request is Windows' own "I'm busy" signal (the
one video players use) and it ends by itself when the command ends.
"""
import os
import subprocess
import sys

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


def main():
    if len(sys.argv) < 2:
        print("usage: keep_awake.py <command> [args...]")
        sys.exit(2)
    k = None
    if os.name == "nt":
        try:
            import ctypes
            k = ctypes.windll.kernel32
            k.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
            print("  (the PC stays awake until this finishes; the screen can still turn off)\n")
        except Exception:
            k = None
    try:
        rc = subprocess.call(sys.argv[1:])
    except KeyboardInterrupt:
        rc = 1
    finally:
        if k is not None:
            k.SetThreadExecutionState(ES_CONTINUOUS)
    sys.exit(rc)


if __name__ == "__main__":
    main()
