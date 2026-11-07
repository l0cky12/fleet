#!/usr/bin/env python3
"""Render the NOMMA IT app `.design-vibes/` HTML mockups to PNGs (light + dark).

Usage:
    /tmp/pwenv/bin/python render_vibes.py [BASE] [CHROME]

Defaults target the known-good layout. Each vibe's landing.html + login.html are
rendered at 1440x900 with data-theme toggled to light and dark, overwriting the 4
PNGs per vibe (16 total). Re-run patterns:
  - adjust BASE / CHROME if the repo or ms-playwright cache path drifts
  - pink/red-dot-blank output => browser missing deps; launch with --no-sandbox
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "/home/liam/Projects/nomma-it-app/.design-vibes"
CHROME = sys.argv[2] if len(sys.argv) > 2 else "/home/liam/.hermes/profiles/orchestrator/home/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome"
VIBES = ["vibe1-classic-heritage", "vibe2-modern-flagship", "vibe3-clean-parade", "vibe4-bold-loud"]
PAGES = ["landing", "login"]
THEMES = ["light", "dark"]


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        for vibe in VIBES:
            vdir = os.path.join(BASE, vibe)
            for pg in PAGES:
                url = "file://" + os.path.join(vdir, f"{pg}.html")
                for theme in THEMES:
                    page.goto(url, wait_until="networkidle", timeout=60000)
                    page.evaluate(
                        "(t)=>{document.documentElement.setAttribute('data-theme', t);}", theme
                    )
                    page.wait_for_timeout(600)
                    out = os.path.join(vdir, f"{pg}-{theme}.png")
                    page.screenshot(path=out)
                    print("rendered", out, flush=True)
        browser.close()


if __name__ == "__main__":
    main()
