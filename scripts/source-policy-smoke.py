#!/usr/bin/env python3
"""Validate the approved direct-feed registry without making network requests."""
import json
from pathlib import Path
from urllib.parse import urlparse

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_headlines_only import blocked_domain

ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "data/world-news.json").read_text(encoding="utf-8"))
registry = json.loads((ROOT / "data/approved-sources.json").read_text(encoding="utf-8"))
by_iso2 = {str(row.get("iso2") or "").upper(): row for row in rows}

for domain in ["facebook.com", "news.google.com"]:
    assert blocked_domain(domain), domain
for domain in ["bhaskar.com", "cnbcindonesia.com"]:
    assert not blocked_domain(domain), domain

checked = 0
for iso2, config in registry.get("countries", {}).items():
    row = by_iso2.get(str(iso2).upper())
    assert row, iso2
    assert (
        config.get("language") == row.get("nativeLanguage")
        or config.get("language") == row.get("language")
    ), iso2
    publishers = config.get("publishers") or []
    assert publishers, iso2
    for source in publishers:
        domain = str(source.get("domain") or "").lower().removeprefix("www.")
        feed = str(source.get("feed") or "").strip()
        assert source.get("status") == "approved", (iso2, source)
        assert domain and not blocked_domain(domain), (iso2, domain)
        parsed = urlparse(feed)
        assert parsed.scheme == "https" and parsed.hostname, (iso2, feed)
        feed_host = parsed.hostname.lower().removeprefix("www.")
        assert feed_host == domain or feed_host.endswith("." + domain), (
            iso2, feed_host, domain
        )
        checked += 1

print(
    f"Direct source registry checks passed for {checked} approved feeds; "
    "blocked-domain checks passed (no live feed requests made)"
)
