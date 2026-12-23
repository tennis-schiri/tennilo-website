#!/usr/bin/env python3
"""Verify uploaded TENNILO pages and their shared framed product logos."""
import io
import os
import re
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = "https://tennilo.de"
BUILD = os.getenv("BUILD_SHA", "manual")[:12]
PRODUCTS = ("score", "clubdisplay", "tournament", "umpire")


def retrieve(path):
    sep = "&" if "?" in path else "?"
    url = f"{ROOT}{path}{sep}deploy_check={BUILD}"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TENNILO-Deploy-Verification/2.0",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
        },
    )
    with urllib.request.urlopen(request, timeout=18) as response:
        return response.read()


def verify_site():
    for lang in ("de", "en"):
        prefix = "/en" if lang == "en" else ""
        homepage = retrieve(f"{prefix}/").decode("utf-8")
        if "TENNILO®" in homepage or "TENNILO (R)" in homepage:
            raise RuntimeError(f"{lang}: unwanted trademark on the homepage")
        if '<details class="tc-nav-products' not in homepage:
            raise RuntimeError(f"{lang}: products dropdown missing")
        if "product-navigation.css" not in homepage:
            raise RuntimeError(f"{lang}: navigation stylesheet missing")
        if "transparent-logos.css" not in homepage:
            raise RuntimeError(f"{lang}: transparency stylesheet missing")

        for product in PRODUCTS:
            image_path = f'/assets/tn-overview-{product}.png'
            if f'src="{image_path}"' not in homepage:
                raise RuntimeError(f"{lang}: homepage badge missing: {product}")
            if f'href="{prefix}/{product}/"' not in homepage:
                raise RuntimeError(f"{lang}: product link missing: {product}")
            details = retrieve(f"{prefix}/{product}/").decode("utf-8")
            if f'src="{image_path}"' not in details:
                raise RuntimeError(f"{lang}: detail page badge missing: {product}")
            if '<details class="tc-nav-products' not in details:
                raise RuntimeError(f"{lang}: detail page navigation missing: {product}")

        support_path = f"{prefix}/score/support/"
        support = retrieve(support_path).decode("utf-8")
        privacy_path = "/en/privacy.html" if lang == "en" else "/datenschutz.html"
        privacy = retrieve(privacy_path).decode("utf-8")
        score = retrieve(f"{prefix}/score/").decode("utf-8")
        if f'href="{support_path}"' not in score or 'mailto:michael@wiedeck.de' not in support or 'id="faq"' not in support:
            raise RuntimeError(f"{lang}: Score support page or link missing")
        if 'id="tennilo-score"' not in privacy or f'{privacy_path}#tennilo-score' not in support:
            raise RuntimeError(f"{lang}: Score app privacy information missing")

        # The compact overview uses a single description instead of the old tier boxes.
        club_card = re.search(r'<article class="tn-product tn-product-clubdisplay">([\s\S]*?)</article>', homepage)
        if not club_card or not all(tier in club_card.group(1) for tier in ("BASIC", "PLUS")):
            raise RuntimeError(f"{lang}: BASIC/PLUS description missing from ClubDisplay homepage card")
        clubdisplay = retrieve(f"{prefix}/clubdisplay/").decode("utf-8")
        if "cd-datasheet-grid" not in clubdisplay or "cd-compare-table" not in clubdisplay:
            raise RuntimeError(f"{lang}: ClubDisplay comparison / PDF cards not live")
        if "window.print()" in clubdisplay:
            raise RuntimeError(f"{lang}: obsolete print-data-sheet button is still live")
        # Compare deployed news dates against this build rather than a fixed article count.
        updates = retrieve(f"{prefix}/updates/").decode("utf-8")
        expected_updates = (Path(__file__).resolve().parents[1] / "public" / prefix.strip("/") / "updates" / "index.html").read_text(encoding="utf-8")
        date_pattern = r'<time datetime="([^"]+)">'
        if re.findall(date_pattern, updates) != re.findall(date_pattern, expected_updates):
            raise RuntimeError(f"{lang}: deployed news dates differ from this build")
        if "score-watch-meilenstein-2026-12-08.webp" in expected_updates and "score-watch-meilenstein-2026-12-08.webp" not in updates:
            raise RuntimeError(f"{lang}: Watch milestone photo missing from live news")

        founders = retrieve(f"{prefix}/founders/").decode("utf-8")
        for product in ("Score", "Tournament", "Umpire", "ClubDisplay"):
            if f"<h3>TENNILO {product}</h3>" not in founders:
                raise RuntimeError(f"{lang}: founders project missing: {product}")

    for document, min_bytes in (
        ("tennilo-clubdisplay-produktdatenblatt-basic-plus.pdf", 1000000),
        ("tennilo-clubdisplay-funktionsuebersicht.pdf", 500000),
    ):
        content = retrieve(f"/assets/{document}")
        if not content.startswith(b"%PDF-") or len(content) < min_bytes:
            raise RuntimeError(f"{document}: current published PDF is missing or outdated")

    # Verify both Score downloads are byte-identical to this release.
    for document in (
        "TENNILO-Score-Kurzanleitung-A4.pdf",
        "TENNILO-Score-Quick-Start-Guide-A4.pdf",
    ):
        expected = (Path(__file__).resolve().parents[1] / "public" / "assets" / document).read_bytes()
        if retrieve(f"/assets/{document}") != expected:
            raise RuntimeError(f"{document}: published Score guide differs from this build")

    for product in PRODUCTS:
        badge = Image.open(io.BytesIO(retrieve(f"/assets/tn-overview-{product}.png")))
        if badge.mode != "RGBA" or badge.size != (1361, 390):
            raise RuntimeError(f"{product}: expected RGBA badge with size 1361x390")
        if badge.getpixel((0, 0))[3] != 0:
            raise RuntimeError(f"{product}: logo has an opaque outer corner")

    print("Live verification passed: DE/EN product navigation, detail pages and transparent badges.")


def main():
    for attempt in range(1, 5):
        try:
            verify_site()
            return
        except Exception as exc:
            print(f"Verification attempt {attempt}/4 failed: {exc}", flush=True)
            if attempt == 4:
                raise
            time.sleep(8)


if __name__ == "__main__":
    main()
