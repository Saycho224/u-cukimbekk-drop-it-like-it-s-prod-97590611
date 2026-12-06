# SPDX-License-Identifier: MIT
"""Drop It Like It's Prod — make.fun bounty entry.

Writes the one-line excuse to $MAKEFUN_OUTPUT_DIR/entry.txt (or
/output/entry.txt) and verifies the written copy is byte-identical to the
shipped entry.txt. Standard library only, no network, deterministic.
"""

import hashlib
import os
import sys
from pathlib import Path

ENTRY = (
    "I asked the database for consent before dropping it. "
    "It returned zero rows, which I interpreted as a yes."
)


def main() -> int:
    if not 1 <= len(ENTRY) <= 280 or not ENTRY.strip():
        print("ERROR: ENTRY must be 1-280 non-whitespace characters", file=sys.stderr)
        return 1
    here = Path(__file__).resolve().parent
    shipped = here / "entry.txt"
    if shipped.is_file():
        shipped_bytes = shipped.read_bytes()
        if shipped_bytes != ENTRY.encode("utf-8"):
            print("ERROR: shipped entry.txt does not match ENTRY", file=sys.stderr)
            return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_bytes(ENTRY.encode("utf-8"))

    # Verify the written copy is byte-identical to the entry (bytes + sha256).
    expected = ENTRY.encode("utf-8")
    written = out_path.read_bytes()
    if written != expected:
        print("ERROR: written entry.txt differs from ENTRY", file=sys.stderr)
        return 1
    expected_sha = hashlib.sha256(expected).hexdigest()
    written_sha = hashlib.sha256(written).hexdigest()
    if written_sha != expected_sha:
        print("ERROR: sha256 mismatch on written entry.txt", file=sys.stderr)
        return 1
    print(f"Wrote {out_path} ({len(expected)} chars, sha256 {written_sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
