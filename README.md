# Project-4-Scraper
Scraper Using Python.


# Quote Scraper

Collects the text, author and tags of each quote into `quotes.json` and `quotes.txt`,
then prints the number of quotes, the most quoted author and the most common tag.

## Source
https://quotes.toscrape.com, a site built for practising web scraping. No login or personal data.

## Run (Python 3.10+)
    python -m venv venv
    venv\Scripts\activate          (Windows)
    source venv/bin/activate       (macOS / Linux)
    pip install -r requirements.txt
    python scraper.py

## Scraping rules
- Checks robots.txt before fetching pages.
- Waits 1 second between page requests and uses a 10 second timeout.
- Sends a descriptive User-Agent.
- Saves nothing if a request fails, so earlier results are not overwritten.
