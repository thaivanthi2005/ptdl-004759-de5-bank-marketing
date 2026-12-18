"""Tải và kiểm tra dữ liệu thô UCI Bank Marketing.

Cách dùng (từ thư mục gốc repo):
    python scripts/download_data.py

File được lưu vào data/raw/ (đã nằm trong .gitignore, không commit lên git).
Script kiểm tra SHA-256 để đảm bảo cả nhóm dùng đúng cùng một bộ dữ liệu.
"""

from __future__ import annotations

import hashlib
import io
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import RAW_DATA_DIR  # noqa: E402

URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
USER_AGENT = "Mozilla/5.0 (bank-marketing-course-project; python-urllib)"

EXPECTED_SHA256 = {
    "bank-full.csv": "d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d",
    "bank-additional-full.csv": "74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8",
    "bank-names.txt": "3899a77082573ed676a7dfce3765a5307915c7f11b1fe2f6f55fd3c5467c12f7",
    "bank-additional-names.txt": "10045462a4c026f858dffa159370c4270510230c1fc63c6c91ca51bba4b3df26",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_wanted(outer_zip_bytes: bytes, wanted: set[str]) -> dict[str, bytes]:
    """Bóc các file cần thiết từ zip lồng nhau (bank.zip, bank-additional.zip)."""
    found: dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(outer_zip_bytes)) as outer:
        for outer_name in outer.namelist():
            if not outer_name.endswith(".zip"):
                continue
            with zipfile.ZipFile(io.BytesIO(outer.read(outer_name))) as inner:
                for info in inner.infolist():
                    if info.is_dir():
                        continue
                    base = PurePosixPath(info.filename).name
                    if base in wanted:
                        found[base] = inner.read(info)
    return found


def main() -> int:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Nếu tất cả file đã có và đúng checksum thì thôi
    all_ok = all(
        (RAW_DATA_DIR / name).exists() and sha256_file(RAW_DATA_DIR / name) == digest
        for name, digest in EXPECTED_SHA256.items()
    )
    if all_ok:
        print("[OK] Dữ liệu thô đã có đủ và đúng SHA-256 trong data/raw/")
        return 0

    print(f"Đang tải: {URL}")
    req = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=180) as resp:
        outer_bytes = resp.read()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_zip = Path(tmp) / "bank+marketing.zip"
        tmp_zip.write_bytes(outer_bytes)
        found = extract_wanted(outer_bytes, set(EXPECTED_SHA256))

    missing = sorted(set(EXPECTED_SHA256) - set(found))
    if missing:
        print(f"[ERROR] Không tìm thấy trong zip: {missing}")
        return 1

    for name, data in found.items():
        actual = sha256_bytes(data)
        expected = EXPECTED_SHA256[name]
        if actual != expected:
            print(f"[ERROR] SHA-256 lệch cho {name}: {actual} != {expected}")
            return 1
        (RAW_DATA_DIR / name).write_bytes(data)
        print(f"[OK] {name}: {len(data):,} bytes, sha256={actual[:16]}...")

    print("Xong. File thô nằm trong data/raw/ (không commit lên git).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
