# Cryptocurrency Price Tracker (Web Scraping + Dashboard)

**Project Title:** Cryptocurrency Price Tracker  
**Author:** [Your Name]  
**Project Type:** Individual Project

## EXECUTIVE SUMMARY
This project builds an automated web scraper using Selenium and BeautifulSoup to extract live cryptocurrency prices from CoinMarketCap and visualize them with an interactive Dash dashboard. The system captures snapshots (top 60 coins), maintains historical logs, generates alerts for significant price movements, and produces CSV/Excel exports for analysis.

## PROJECT OVERVIEW
**Objective:** Build a complete pipeline for live crypto data collection and visualization.

**Scope:** Scrape CoinMarketCap (top 60), clean data, store snapshots/history, generate alerts, and present a dashboard.

## TECHNOLOGY STACK
- Python 3.13  
- Selenium + chromedriver_autoinstaller  
- BeautifulSoup4 (bs4)  
- Pandas  
- Dash + Plotly + Dash Bootstrap Components  
- CSV / Excel for storage

## ARCHITECTURE & IMPLEMENTATION
1. **Scraper (scraper.py)** — Selenium loads CoinMarketCap, scrolls to lazy-load rows, extracts name, symbol, price, 24h change, market cap, and volume using BeautifulSoup, saves to `data/crypto_snapshot.csv` and appends to `data/crypto_history.csv`.
2. **Alerts (alerts.py)** — Reads snapshot and writes `logs/alerts.csv` for coins with |24h_change| >= 5%.
3. **Dashboard (dashboard.py)** — Reads snapshot & history, shows coin summary, price chart, market overview (top 60), and recent alerts (fallback to top movers if no alerts). Auto-refreshes every 30s.
4. **Persistence** — CSV files store snapshot and historical records.

## USAGE
1. `pip install -r requirements.txt`  
2. `python scraper.py`  
3. `python alerts.py`  
4. `python dashboard.py` → open `http://127.0.0.1:8050/`

## OUTPUT / RESULTS
- `data/crypto_snapshot.csv` — latest top 60 snapshot  
- `data/crypto_history.csv` — appended historical snapshots  
- `logs/alerts.csv` — alerts generated

*(Insert screenshots from /screenshots here)*

## CHALLENGES & SOLUTIONS
- Lazy-loading of rows → solved by automated scrolling + waits.  
- Driver version mismatch → solved by `chromedriver_autoinstaller`.  
- CSV corruption on interrupted writes → avoided by atomic writes and simple append pattern.

## CONCLUSION
This project demonstrates robust dynamic web scraping, data processing, and interactive visualization. Future work: database persistence, deployment, technical indicators, and notification integrations.

