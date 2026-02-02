import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI
import uvicorn

app = FastAPI()

# --- SETTINGS ---
GBP_TO_EUR = 1.19  # We will assume this rate for now
IMPORT_COST = 400  # VRT, Plates, and Transport from NI

def get_deal_score(price, year):
    # Market averages for 77kWh models in Ireland
    averages = {2021: 25500, 2022: 31000, 2023: 38000}
    avg = averages.get(year, 35000)
    # Score logic: Lower price = Higher score
    score = int((avg / price) * 80)
    return min(score, 100)

@app.get("/deals")
def fetch_deals():
    results = []
    
    # --- 1. SCRAPE USEDCARSNI (Belfast/NI) ---
    try:
        ni_url = "https://www.usedcarsni.com/search-results?make=38&model=148106742"
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(ni_url, headers=headers, timeout=5)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Look for car listings on the page
        listings = soup.find_all('article', class_='search-result')
        for item in listings:
            title = item.find('h2').text.strip()
            
            # --- 77kWh FILTER ---
            if "77kwh" in title.lower() or "pro" in title.lower():
                price_str = item.find('span', class_='price').text
                price_gbp = int(''.join(filter(str.isdigit, price_str)))
                
                # Convert to Euro and add Import Cost
                price_eur = int((price_gbp * GBP_TO_EUR) + IMPORT_COST)
                
                results.append({
                    "title": title,
                    "price": f"€{price_eur:,}",
                    "score": get_deal_score(price_eur, 2021),
                    "source": "NI Import",
                    "link": "https://www.usedcarsni.com"
                })
    except Exception as e:
        print(f"NI Error: {e}")

    # --- 2. SIMULATE DONEDEAL (ROI) ---
    # DoneDeal blocks standard scrapers, so we add a "placeholder" 
    # until we set up the Advanced Scraper in Step 3.
    results.append({
        "title": "VW ID.4 Pro Performance 77kWh (Example)",
        "price": "€24,950",
        "score": 82,
        "source": "DoneDeal ROI",
        "link": "https://www.donedeal.ie"
    })

    # Sort by best deal score
    results.sort(key=lambda x: x['score'], reverse=True)
    return results

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)