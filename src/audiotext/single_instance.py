"""Guarantee that only one bot instance runs per database/token at a time."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Final

LOG: Final[logging.Logger] = logging.getLogger("audiotext.single_instance")
LOCK_FILE_NAME: Final[str] = "bot.lock"


def _lock_file_path(database_path: Path) -> Path:
    return database_path.parent / LOCK_FILE_NAME


def _pid_is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # The process exists but belongs to another user.
        return True
    return True


def acquire_single_instance_lock(database_path: Path) -> int:
    """Atomically claim a per-bot lock file, blocking duplicate instances.

    Returns the file descriptor of the held lock; raises SystemExit if another
    live bot instance is already polling for this database/token.
    """
    lock_path: Path = _lock_file_path(database_path)
    lock_path.parent.mkdir(parents=True, exist_ok=True)

    for _ in range(3):
        try:
            lock_fd: int = os.open(
                lock_path,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )
        except FileExistsError:
            existing_pid: int | None = None
            try:
                existing_pid = int(lock_path.read_text().strip())
            except ValueError:
                existing_pid = None
            except OSError:
                lock_path.unlink(missing_ok=True)
                continue

            if existing_pid is not None and _pid_is_alive(existing_pid):
                LOG.error(
                    "Another instance appears to be running (pid %s); refusing to start",
                    existing_pid,
                )
                raise SystemExit(
                    "Refusing to start: another bot instance (pid "
                    f"{existing_pid}) holds the lock. If it is stale, remove "
                    f"{lock_path} and retry."
                )

            # Stale lock from a crashed process; clear it and retry.
            lock_path.unlink(missing_ok=True)
            continue
        else:
            os.write(lock_fd, f"{os.getpid()}\n".encode())
            return lock_fd

    LOG.error("Could not acquire the single-instance lock at %s", lock_path)
    raise SystemExit(f"Could not acquire the single-instance lock at {lock_path}")


def release_single_instance_lock(database_path: Path, lock_fd: int) -> None:
    """Release a lock previously claimed with ``acquire_single_instance_lock``."""
    os.close(lock_fd)
    _lock_file_path(database_path).unlink(missing_ok=True)
