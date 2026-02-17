# URL Shortener

Simple privacy-first URL shortener.

## Features

- Shorten URLs with custom short codes
- Click tracking
- REST API
- SQLite database

## Tech Stack

- Python 3
- Flask
- SQLite

## Setup

```bash
pip install -r requirements.txt
python app.py
```

## API

```bash
# Shorten URL
curl -X POST https://yoursite.com/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'

# Get all URLs
curl https://yoursite.com/api/urls
```
