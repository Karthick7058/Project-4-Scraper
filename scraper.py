"""Scrape quotes from quotes.toscrape.com into JSON and text files (Python 3.10+)."""

import json
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com/"
HEADERS = {"User-Agent": "InternCircle-learning-project (student scraper)"}
TIMEOUT = 10      # seconds to wait for the server
DELAY = 1         # seconds between requests
FOLDER = Path(__file__).parent

# All selectors are here, so a change to the site is easy to fix.
QUOTE = "div.quote"
TEXT = "span.text"
AUTHOR = "small.author"
TAG = "a.tag"
NEXT = "li.next a"


def load_robots(session):
    """Read the site's robots.txt. A 404 means it sets no rules."""
    robots = RobotFileParser()
    response = session.get(urljoin(BASE_URL, "/robots.txt"), timeout=TIMEOUT)
    if response.status_code == 404:
        robots.parse([])
    else:
        response.raise_for_status()
        robots.parse(response.text.splitlines())
    return robots


def parse_page(html):
    """Return the quotes on one page and the link to the next page (or None)."""
    soup = BeautifulSoup(html, "html.parser")
    quotes = []
    for block in soup.select(QUOTE):
        text = block.select_one(TEXT)
        author = block.select_one(AUTHOR)
        if text is None or author is None:  # never call get_text on None
            print("Warning: skipped a quote with missing text or author.")
            continue
        quotes.append({
            "text": text.get_text(strip=True),
            "author": author.get_text(strip=True),
            "tags": [tag.get_text(strip=True) for tag in block.select(TAG)],
        })
    link = soup.select_one(NEXT)
    return quotes, link.get("href") if link else None


def scrape():
    """Follow the Next links and collect every quote."""
    quotes, url, visited = [], BASE_URL, set()
    with requests.Session() as session:
        session.headers.update(HEADERS)
        robots = load_robots(session)
        while url and url not in visited:  # "visited" prevents endless loops
            if not robots.can_fetch(HEADERS["User-Agent"], url):
                print(f"robots.txt does not allow {url}. Stopping.")
                break
            visited.add(url)
            time.sleep(DELAY)
            print(f"Fetching {url}")
            response = session.get(url, timeout=TIMEOUT)
            response.raise_for_status()
            response.encoding = "utf-8"  # keeps curly quotes and accents correct
            found, next_link = parse_page(response.text)
            quotes.extend(found)
            url = urljoin(url, next_link) if next_link else None
    return quotes


def save(quotes):
    """Write the quotes as JSON and as readable text."""
    with open(FOLDER / "quotes.json", "w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)
    with open(FOLDER / "quotes.txt", "w", encoding="utf-8") as f:
        for number, quote in enumerate(quotes, start=1):
            tags = ", ".join(quote["tags"]) or "none"
            f.write(f"{number}. {quote['text']}\n"
                    f"   Author: {quote['author']}\n"
                    f"   Tags: {tags}\n\n")


def top(items):
    """Describe the most frequent item or items, including ties."""
    counts = Counter(items)
    if not counts:
        return "none"
    highest = max(counts.values())
    names = sorted(name for name, count in counts.items() if count == highest)
    return f"{', '.join(names)} ({highest})"


def main():
    try:
        quotes = scrape()
        if not quotes:
            print("No quotes found. Old output files were left unchanged.")
            return 1
        save(quotes)
    except requests.RequestException as error:
        print(f"Request failed: {error}\nNothing was saved.")
        return 1
    except OSError as error:
        print(f"Could not write the output files: {error}")
        return 1

    print(f"\nQuotes saved      : {len(quotes)}")
    print(f"Most quoted author: {top(q['author'] for q in quotes)}")
    print(f"Most common tag   : {top(t for q in quotes for t in q['tags'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
