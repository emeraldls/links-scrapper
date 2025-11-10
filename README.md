# Link Scraper

Web scraper that extracts links from any website and generates AI-powered summaries using GPT-4.

## Installation

```bash
pip install -r requirements.txt
playwright install chromium
```

## Usage

### Development

```bash
python app.py
```

Open http://localhost:5000 and enter:
- URL to scrape
- Max scrolls (default: 2)
- OpenAI API key (optional - leave blank for basic summaries)

Results are saved to `links_data.json`.

### Production Deployment

**Using Docker:**

```bash
# Build the image
docker build -t link-scraper .

# Run the container
docker run -d -p 5000:5000 --name link-scraper link-scraper
```

## Privacy

API keys are never stored. They're only used for the current request. Verify by checking the source code.

