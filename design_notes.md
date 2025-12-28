# Design Notes

## Static vs JS Fallback
- Strategy: We use a "Static-First" approach using `httpx`. If the returned HTML text content is less than 500 characters, we trigger the Playwright fallback, assuming the page is a JS-heavy SPA (Single Page Application).

## Wait Strategy for JS
- [x] Network idle
- [ ] Fixed sleep
- [x] Wait for selectors
- Details: We use `wait_until="networkidle"` in Playwright to ensure dynamic content is loaded. We also use a small 1.5s delay during scrolling to allow lazy-loaded elements to appear.

## Click & Scroll Strategy
- Click flows implemented: We target common "Load More" text and ARIA-role "tab" buttons.
- Scroll / pagination approach: Infinite scroll simulation by triggering 3 major scroll events.
- Stop conditions: Maximum of 3 scrolls or timeout.

## Section Grouping & Labels
- How you group DOM into sections: We prioritize semantic landmarks (`<main>`, `<section>`, `<article>`). If missing, we fallback to top-level `<div>` elements.
- How you derive section `type` and `label`: Labels are derived from the first `h1-h3` found in the section, or the first 6 words of the text if no heading exists.

## Noise Filtering & Truncation
- What you filter out: Elements with fewer than 20 characters are ignored to skip tiny UI noise.
- How you truncate `rawHtml` and set `truncated`: `rawHtml` is capped at 1000 characters; if exceeded, the `truncated` boolean is set to `true`.