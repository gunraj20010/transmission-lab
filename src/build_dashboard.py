#!/usr/bin/env python3
"""Build standalone Transmission Lab dashboard (no CDN, vanilla JS)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "src/dashboard_template.html")

def main():
    data = json.load(open(os.path.join(ROOT, "data/refinancing_wall.json")))
    html = open(TEMPLATE).read().replace("__DATA__", json.dumps(data))
    open(os.path.join(ROOT, "index.html"), "w").write(html)
    print("dashboard bytes", len(html), "firms", data["universe_size"])

if __name__ == "__main__":
    main()
