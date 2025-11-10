# Link Scraper

Web scraper that extracts links from any website and generates AI-powered summaries using GPT-4.

## Installation

```bash
pip install playwright aiohttp beautifulsoup4 langchain-openai flask
playwright install chromium
```

## Usage

Start the web server:

```bash
python app.py
```

Open http://localhost:5000 and enter:
- URL to scrape
- OpenAI API key (optional - leave blank for basic summaries)

Results are saved to `links_data.json`.

## Privacy

API keys are never stored. They're only used for the current request. Verify by checking the source code.

