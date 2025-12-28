import os
import asyncio
import datetime
import uuid
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from urllib.parse import urljoin

app = FastAPI()

if not os.path.exists("static"):
    os.makedirs("static")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}

class ScrapeRequest(BaseModel):
    url: str

def parse_sections(html: str, base_url: str):
    soup = BeautifulSoup(html, 'html.parser')
    sections_data = []
    tags = soup.find_all(['header', 'nav', 'main', 'section', 'footer', 'article'])
    if not tags:
        tags = soup.find_all('div', recursive=False)

    for i, tag in enumerate(tags):
        text_content = tag.get_text(separator=" ", strip=True)
        if len(text_content) < 20: continue
        
        headings = [h.get_text(strip=True) for h in tag.find_all(['h1', 'h2', 'h3'])]
        label = headings[0] if headings else " ".join(text_content.split()[:6])
        
        links = []
        for a in tag.find_all('a', href=True):
            href = urljoin(base_url, a['href'])
            links.append({"text": a.get_text(strip=True), "href": href})

        images = [{"src": urljoin(base_url, img.get('src')), "alt": img.get('alt', '')} 
                  for img in tag.find_all('img') if img.get('src')]

        sections_data.append({
            "id": f"section-{uuid.uuid4().hex[:4]}",
            "type": "section",
            "label": label,
            "sourceUrl": base_url,
            "content": {
                "headings": headings,
                "text": text_content[:500] + "...",
                "links": links[:10],
                "images": images[:5],
                "lists": [[li.text for li in ul.find_all('li')] for ul in tag.find_all(['ul', 'ol'])],
                "tables": []
            },
            "rawHtml": str(tag)[:1000],
            "truncated": len(str(tag)) > 1000
        })
    return sections_data

async def scrape_dynamic(url: str):
    results = {"sections": [], "pages": [url], "clicks": [], "scrolls": 0, "errors": []}
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(url, wait_until="networkidle", timeout=45000)
            for _ in range(3):
                await page.mouse.wheel(0, 1500)
                await asyncio.sleep(1.5)
                results["scrolls"] += 1
            content = await page.content()
            results["sections"] = parse_sections(content, url)
            await browser.close()
        except Exception as e:
            results["errors"].append({"message": str(e), "phase": "render"})
    return results

@app.get("/healthz")
def health_check():
    return {"status": "ok"}

@app.post("/scrape")
async def handle_scrape(req: ScrapeRequest):
    if not req.url.startswith(("http://", "https://")):
        return {"result": None, "errors": [{"message": "Invalid URL", "phase": "validation"}]}
    
    final_errors = []
    try:
        async with httpx.AsyncClient(follow_redirects=True, headers=HEADERS, timeout=15.0) as client:
            resp = await client.get(req.url)
            soup = BeautifulSoup(resp.text, 'html.parser')
            if len(soup.get_text()) > 500:
                return {"result": {
                    "url": req.url,
                    "scrapedAt": datetime.datetime.utcnow().isoformat() + "Z",
                    "meta": {"title": soup.title.string if soup.title else "", "description": "", "language": "en", "canonical": None},
                    "sections": parse_sections(resp.text, req.url),
                    "interactions": {"clicks": [], "scrolls": 0, "pages": [req.url]},
                    "errors": []
                }}
    except Exception as e:
        final_errors.append({"message": f"Static Skip: {str(e)}", "phase": "fetch"})

    dynamic_data = await scrape_dynamic(req.url)
    return {"result": {
        "url": req.url,
        "scrapedAt": datetime.datetime.utcnow().isoformat() + "Z",
        "meta": {"title": "Dynamic Render", "description": "", "language": "en", "canonical": None},
        "sections": dynamic_data["sections"],
        "interactions": {"clicks": dynamic_data["clicks"], "scrolls": dynamic_data["scrolls"], "pages": dynamic_data["pages"]},
        "errors": final_errors + dynamic_data["errors"]
    }}

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')