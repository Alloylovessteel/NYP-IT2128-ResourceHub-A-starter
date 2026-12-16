"""Local persistent keys and document storage."""
import os
import secrets
from pathlib import Path
from cryptography.fernet import Fernet


def initialise_keys(directory: Path, *, database=None):
    # Never silently replace missing keys for an existing database.
    if database is not None and Path(database).exists():
        load_document_cipher(directory)
        load_session_secret(directory)
        return
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    for name, value in (("document.key", Fernet.generate_key()),
                        ("session.key", secrets.token_hex(32).encode("ascii"))):
        target = directory / name
        try:
            fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "wb") as handle:
            handle.write(value)
    # Check the existing or newly created keys, never silently overwrite.
    load_document_cipher(directory)
    load_session_secret(directory)


def load_document_cipher(directory: Path):
    return Fernet((directory / "document.key").read_bytes().strip())


def load_session_secret(directory: Path):
    value = (directory / "session.key").read_text(encoding="ascii").strip()
    if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError("Invalid local session key")
    return value


def store_content(cipher, resource_id: int, content: str) -> str:
    """Convert document text to its stored representation."""
    return content


def restore_content(cipher, resource_id: int, stored: str) -> str:
    """Recover document text from its stored representation."""
    return stored
