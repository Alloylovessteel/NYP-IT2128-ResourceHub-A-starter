from resourcehub import ROOT
from resourcehub.crypto import initialise_keys

if __name__ == "__main__":
    try:
        initialise_keys(ROOT / "private", database=ROOT / "instance" / "resourcehub.db")
    except (OSError, ValueError):
        raise SystemExit("Local keys are missing or invalid. Restore the original keys; do not overwrite an existing database or generate replacement keys accidentally. See README.md.") from None
    print("Local keys are ready. Existing keys were not overwritten.")
