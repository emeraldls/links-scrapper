from flask import Flask, render_template, request, jsonify
import asyncio
import sys
import os
from main import scrape_and_summarize

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scrape', methods=['POST'])
def scrape():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid JSON data'}), 400
            
        target_url = data.get('url', '').strip()
        api_key = data.get('apiKey', '').strip() or None
        max_scrolls = int(data.get('maxScrolls', 2))
        
        if not target_url:
            return jsonify({'error': 'URL is required'}), 400
        
        max_scrolls = max(1, min(max_scrolls, 20))
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(scrape_and_summarize(target_url, api_key, max_scrolls))
        loop.close()
        
        return jsonify({'links': result})
    except Exception as e:
        print(f"Error in /scrape: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
