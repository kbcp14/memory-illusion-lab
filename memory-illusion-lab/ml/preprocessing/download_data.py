"""
Memory Illusion Lab — Dataset Download Script
Downloads the DRM false memory dataset from OSF (https://osf.io/p5jrh/)
"""

import os
import urllib.request
from pathlib import Path

RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw"

FILES = {
    "full.csv": "https://osf.io/download/tjfgn/",
    "lure_final.csv": "https://osf.io/download/9rdn3/",
    "studied_final.csv": "https://osf.io/download/e825h/",
    "Order_of_Presentation.csv": "https://osf.io/download/vsc34/",
    "DRMwordlists_used.csv": "https://osf.io/download/g978x/",
}


def download_file(filename: str, url: str) -> None:
    dest = RAW_DATA_DIR / filename
    if dest.exists():
        print(f"  [SKIP] {filename} already exists ({dest.stat().st_size:,} bytes)")
        return
    print(f"  [DOWNLOAD] {filename} from {url} ...")
    urllib.request.urlretrieve(url, dest)
    print(f"  [OK] {filename} saved ({dest.stat().st_size:,} bytes)")


def main() -> None:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading DRM dataset to: {RAW_DATA_DIR}\n")
    for filename, url in FILES.items():
        download_file(filename, url)
    print("\nAll downloads complete.")
    print("You can now run: python ml/preprocessing/preprocess.py")


if __name__ == "__main__":
    main()
