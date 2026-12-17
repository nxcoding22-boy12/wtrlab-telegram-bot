import os
import re
from pathlib import Path
import requests
from bs4 import BeautifulSoup

URL = os.getenv("TARGET_URL", "").strip()
if not URL:
    raise ValueError("TARGET_URL is empty.")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
        "Chrome/120.0.0.0 Mobile Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

def main():
    resp = requests.get(URL, headers=HEADERS, timeout=25)
    print("Status Code:", resp.status_code)
    resp.raise_for_status()

    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)

    # Raw HTML bhi save karein taaki selectors check kar sakein
    (out_dir / "raw.html").write_text(resp.text, encoding="utf-8")

    soup = BeautifulSoup(resp.text, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else "chapter"
    safe_name = re.sub(r"[^A-Za-z0-9 _-]", "_", title)[:60].strip() or "chapter"

    paragraphs = [
        p.get_text(" ", strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ]

    text_out = f"Title: {title}\nURL: {URL}\nParagraphs found: {len(paragraphs)}\n\n" + "\n\n".join(paragraphs)
    (out_dir / f"{safe_name}.txt").write_text(text_out, encoding="utf-8")
    print(f"Saved {len(paragraphs)} paragraphs to output/{safe_name}.txt")

if __name__ == "__main__":
    main()
  
