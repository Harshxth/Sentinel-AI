"""
Download the SoAI Community Datathon 2023 stress detection dataset from Kaggle.

Prerequisites:
    1. pip install kaggle  (already in requirements.txt)
    2. Kaggle API credentials at ~/.kaggle/kaggle.json
       (download from https://www.kaggle.com/settings -> Account -> Create New Token)
    3. Accept the competition rules at:
       https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection

Usage:
    python scripts/download_data.py
"""

from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

COMPETITION = "soaicommunitydatathon23-stress-detection"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"


def download() -> None:
    """Download the competition zip via the Kaggle CLI and extract it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading '{COMPETITION}' to {DATA_DIR} ...")

    result = subprocess.run(
        [
            "kaggle",
            "competitions",
            "download",
            "-c",
            COMPETITION,
            "-p",
            str(DATA_DIR),
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print("[error] Kaggle CLI download failed.")
        print(result.stderr)
        print("\nChecklist:")
        print("  1. pip install kaggle")
        print("  2. Place kaggle.json in ~/.kaggle/ (chmod 600 on Unix)")
        print(
            "  3. Accept competition rules at "
            f"https://www.kaggle.com/competitions/{COMPETITION}"
        )
        sys.exit(1)

    zip_path = DATA_DIR / f"{COMPETITION}.zip"
    if not zip_path.exists():
        print(f"[error] Expected {zip_path} after download but not found.")
        sys.exit(1)

    print(f"Extracting {zip_path.name} ...")
    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(DATA_DIR)

    print(f"\nDone. Files in {DATA_DIR}:")
    for item in sorted(DATA_DIR.iterdir()):
        size_kb = item.stat().st_size / 1024
        print(f"  {item.name:<40} {size_kb:>10.1f} KB")


if __name__ == "__main__":
    download()
