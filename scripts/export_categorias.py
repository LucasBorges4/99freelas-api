#!/usr/bin/env python3
"""Utility to fetch and export known categories from 99Freelas."""
from __future__ import annotations

import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.99freelas.com.br"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; freelas99-cat/1.0)"}


def fetch_categories() -> dict:
    """Extract categories from the projects page filters."""
    r = requests.get(f"{BASE}/projects", headers=HEADERS, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    # Find category select/options
    cats = {}
    select = soup.select_one('select[name="categoria"]')
    if select:
        for opt in select.select("option"):
            val = opt.get("value", "").strip()
            label = opt.get_text(strip=True)
            if val and val != "todas":
                cats[val] = label

    # Also try to find from sidebar/category links
    for link in soup.select('a[href*="/category/"]'):
        href = link.get("href", "")
        match = re.search(r"/category/([^/]+)", href)
        if match:
            slug = match.group(1)
            if slug not in cats:
                cats[slug] = link.get_text(strip=True)

    return cats


def main():
    print("Buscando categorias do 99Freelas...")
    cats = fetch_categories()

    if cats:
        print(f"Encontradas {len(cats)} categorias:")
        for slug, nome in sorted(cats.items()):
            print(f"  {slug}: {nome}")

        # Save to JSON
        out = Path(__file__).parent.parent / "docs" / "categorias.json"
        out.write_text(json.dumps(cats, ensure_ascii=False, indent=2))
        print(f"\nSalvo em {out}")
    else:
        print("Nenhuma categoria encontrada (site pode ter mudado)")


if __name__ == "__main__":
    main()