# Firecrawl Integration — OKTIMAS

## Overview
Firecrawl (https://github.com/mendableai/firecrawl) — web crawling and scraping tool. Integrated as `brain/firecrawl_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_firecrawl_available()` — check if firecrawl package is importable
- `firecrawl_get_info()` — return integration info
- `firecrawl_crawl_url(url, limit, scrape_options)` — crawl a URL
- `firecrawl_scrape_url(url, scrape_options)` — scrape a single URL
- `firecrawl_memory_add(text, namespace)` — add to OKTIMAS memory
- `firecrawl_memory_search(query, namespace, k)` — search OKTIMAS memory

## Usage
```python
from brain.firecrawl_integration import (
    is_firecrawl_available, firecrawl_get_info,
    firecrawl_crawl_url, firecrawl_scrape_url,
    firecrawl_memory_add, firecrawl_memory_search,
)

info = firecrawl_get_info()

# Crawl a website
result = firecrawl_crawl_url("https://example.com", limit=5)

# Scrape a single page
result = firecrawl_scrape_url("https://example.com")

# Memory
firecrawl_memory_add("Website scraped", namespace="firecrawl")
results = firecrawl_memory_search("example", namespace="firecrawl", k=3)
```

## Tests
`python -m unittest tests.test_firecrawl_integration -v`

## Attribution
Native OKTIMAS wrapper around Firecrawl concepts. Original under MIT license.