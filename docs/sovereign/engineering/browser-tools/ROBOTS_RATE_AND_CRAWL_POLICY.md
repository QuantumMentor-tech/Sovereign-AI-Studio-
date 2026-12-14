# Robots, Rate, and Crawl Policy

- **Robots**: `RobotsPolicyService` parses `robots.txt` for `SovereignAIStudio-Research/1.0`, honors `Disallow` and `Crawl-delay`, and records `robots_state` (`allowed`, `disallowed`, `unavailable`).
- **Rate Limits**: Maximum 4 concurrent global requests, 1 concurrent request per origin, minimum 1.0s delay per origin, maximum 20 pages per research run, and bounded daily per-origin quota.
- **No Crawling/Scraping**: Unrestricted crawling, website mirroring, and unapproved search-engine scraping are prohibited.
