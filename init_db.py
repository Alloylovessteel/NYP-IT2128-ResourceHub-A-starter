from werkzeug.security import generate_password_hash
from resourcehub import ROOT
from resourcehub.crypto import load_document_cipher, load_session_secret
from resourcehub.seed import initialise_database
from resourcehub.validation import current_time

if __name__ == "__main__":
    try:
        cipher = load_document_cipher(ROOT / "private")
        load_session_secret(ROOT / "private")
    except (OSError, ValueError):
        raise SystemExit("Local keys are missing or invalid. See README.md before resetting the database.") from None
    initialise_database(ROOT / "instance" / "resourcehub.db", cipher,
                        current_time(), lambda password: generate_password_hash(password, method="scrypt"))
    print("Created/reset fictional ResourceHub database. Existing local data was replaced.")
