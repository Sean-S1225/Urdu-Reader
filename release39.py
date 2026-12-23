"""Build only the local staging archive. Preserve the M38 snapshot."""
from pathlib import Path
from release38 import build

if __name__ == "__main__":
    build(Path("artifacts/Lafz-Web-M39.zip"), Path("reports/m39"))
