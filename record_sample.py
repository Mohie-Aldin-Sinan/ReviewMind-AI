"""Record a real analysis so the hosted demo can replay it.

Runs the same two steps the dashboard runs for a CSV upload: import the
reviews, then analyse them with Gemini. The result is saved as
frontend/sample-analysis.json, which the GitHub Pages copy loads.

Usage (with the backend running on http://127.0.0.1:8000):

    python record_sample.py datasets/mobile_app_reviews_sample.csv "Your App"
"""

import json
import sys
import urllib.request
from pathlib import Path

BASE_URL = "http://127.0.0.1:8000"
OUTPUT = Path(__file__).parent / "frontend" / "sample-analysis.json"


def post(path: str, body: dict) -> dict:
    request = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('Usage: python record_sample.py <reviews.csv> "<product name>"')

    csv_path, product_name = Path(sys.argv[1]), sys.argv[2]
    imported = post("/api/import/csv", {"csv_text": csv_path.read_text(encoding="utf-8")})
    print(f"Imported {imported['count']} reviews from {csv_path.name}")

    analysis = post("/api/analyze", {"product_name": product_name, "reviews": imported["reviews"]})
    OUTPUT.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
