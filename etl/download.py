"""Download cadastre data from either Yurukov's mirror or KAIS directly.

Usage:
    python etl/download.py --source yurukov-mirror --area sofia
    python etl/download.py --source kais --area sofia
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


# TODO: These URLs need to be resolved from Yurukov's post at
# https://yurukov.net/blog/2025/opendata-kais-problemi/
# He rehosts on pcloud and rotates mirrors. Best to fetch the blog post
# once and extract current archive URLs, then hardcode with a comment
# noting the fetch date.
YURUKOV_MIRRORS: dict[str, str] = {
    # "sofia": "https://...",
}


KAIS_BASE_URL = "https://kais.cadastre.bg/bg/OpenData"


def download_yurukov_mirror(area: str, dest: Path) -> None:
    """Pull pre-processed GeoJSON + CSV from Yurukov's mirror."""
    dest.mkdir(parents=True, exist_ok=True)
    if area not in YURUKOV_MIRRORS:
        raise SystemExit(
            f"No mirror URL configured for area '{area}'. "
            f"Add it to YURUKOV_MIRRORS in etl/download.py."
        )
    # TODO: streaming download with tqdm, unzip, verify checksums
    raise NotImplementedError("Wire up requests + tqdm here.")


def download_kais_direct(area: str, dest: Path) -> None:
    """Pull SHP archives directly from КАИС OpenData portal.

    The portal is JavaScript-heavy — the actual archive links are behind an
    async fetch. Either scrape via Playwright/Selenium, or find the
    underlying API endpoint by watching browser devtools while clicking
    the download button.
    """
    dest.mkdir(parents=True, exist_ok=True)
    raise NotImplementedError(
        "Reverse-engineer the KAIS OpenData download endpoint and wire it in."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        choices=["yurukov-mirror", "kais"],
        default="yurukov-mirror",
        help="Where to fetch data from.",
    )
    parser.add_argument(
        "--area",
        default="sofia",
        help="Administrative area to download. MVP supports 'sofia' only.",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=Path("data/raw"),
        help="Destination directory.",
    )
    args = parser.parse_args()

    if args.source == "yurukov-mirror":
        download_yurukov_mirror(args.area, args.dest)
    else:
        download_kais_direct(args.area, args.dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
