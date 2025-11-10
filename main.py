from playwright.async_api import async_playwright
import aiohttp
import asyncio
from bs4 import BeautifulSoup
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv
import json

load_dotenv()

async def verify(session, url):
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=5), allow_redirects=True) as r:
            return r.status < 400
    except:
        return False

async def fetch_page_summary_source(session, url):
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as res:
            if res.status >= 400:
                return ""

            html = await res.text()
            soup = BeautifulSoup(html, "html.parser")

            title = soup.title.string.strip() if soup.title else ""
            desc_tag = soup.find("meta", attrs={"name": "description"})
            desc = desc_tag["content"].strip() if desc_tag else ""

            paragraphs = soup.find_all("p")
            text = " ".join([p.get_text(strip=True) for p in paragraphs[:20]])

            return f"TITLE: {title}\nDESC: {desc}\nTEXT: {text}"
    except Exception:
        return ""

async def generate_ai_summary(page_content, api_key=None):
    """Generate a 2-4 sentence summary using OpenAI GPT-4"""
    if not page_content or page_content.strip() == "TITLE: \nDESC: \nTEXT: ":
        return "No content available for this link."
    
    if not api_key:
        lines = page_content.split('\n')
        title = lines[0].replace('TITLE: ', '') if len(lines) > 0 else ''
        desc = lines[1].replace('DESC: ', '') if len(lines) > 1 else ''
        
        if title and desc:
            return f"{title} - {desc}"
        elif title:
            return title
        elif desc:
            return desc
        else:
            return "No summary available (API key required for AI summary)"
    
    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.3, api_key=api_key)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that summarizes web content concisely."),
            ("user", """Based on the following webpage information, provide a clear 2-4 sentence summary that describes what this link is about:

{content}

Summary:""")
        ])
        
        chain = prompt | llm
        response = await chain.ainvoke({"content": page_content})
        return response.content.strip()
    except Exception as e:
        print(f"Error generating AI summary: {e}")
        return "Unable to generate summary."

async def process_link(session, url, api_key=None):
    is_valid = await verify(session, url)
    if is_valid:
        page_content = await fetch_page_summary_source(session, url)
        ai_summary = await generate_ai_summary(page_content, api_key)
        return url, ai_summary
    return None

async def scrape_and_summarize(target_url, api_key=None, max_scrolls=2):
    async with async_playwright() as p:
        # Always use headless in production
        browser = await p.chromium.launch(headless=True, timeout=60000)
        page = await browser.new_page()
        await page.goto(target_url)

        scroll_count = 0
        prev_height = 0

        while scroll_count < max_scrolls:
            print("Scrolling...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1500)

            curr_height = await page.evaluate("document.body.scrollHeight")
            if curr_height == prev_height:
                print("No more content.")
                break

            prev_height = curr_height
            scroll_count += 1

        anchors = await page.locator("a").all()
        raw_links = [await a.get_attribute("href") for a in anchors]
        links = list(set([l for l in raw_links if l and l.startswith("http")]))

        await browser.close()

    print(f"Found {len(links)} unique links. Processing in parallel...")

    async with aiohttp.ClientSession() as session:
        tasks = [process_link(session, url, api_key) for url in links]
        results = await asyncio.gather(*tasks)

    result = {url: summary for r in results if r is not None for url, summary in [r]}

    print(f"\nValid Links: {len(result)}")

    for url, summary in result.items():
        print(f"\n--- {url} ---")
        print(summary)


    with open("links_data.json", "w") as f:
        json.dump(result, f, indent=2)
    
    print("\n✓ Data saved to links_data.json")

    return result
