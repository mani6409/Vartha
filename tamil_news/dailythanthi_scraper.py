import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
import concurrent.futures
from datetime import date, timedelta
import os
import threading
from urllib.parse import urlparse

def get_category(url):
    path = urlparse(url).path.lower()
    if '/cinema' in path: return 'Entertainment'
    if '/sports' in path: return 'Sports'
    if '/business' in path: return 'Finance'
    # Daily Thanthi has no politics section: /news/ is general news
    # (Tamil Nadu, India, breaking, features), plus world and weather.
    if '/news/world/' in path: return 'World'
    if '/news/weather/' in path: return 'Weather'
    if '/news/' in path: return 'News'
    return None


def fetch_article(url, category, session):
    try:
        res = session.get(url, timeout=10)
        if res.status_code != 200: return None
        
        soup = BeautifulSoup(res.text, 'html.parser')
        
        h1 = soup.find('h1')
        title = h1.text.strip() if h1 else 'No Title'
        
        pub_date = 'No Date'
        for ld in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(ld.string)
                if isinstance(data, dict) and 'datePublished' in data:
                    pub_date = data['datePublished']
                    break
            except: pass

        paragraphs = []
        for p in soup.find_all('p'):
            text = p.text.strip()
            if text == 'Follow Us' or text.startswith('© dailythanthi') or text.startswith('Powered by'):
                continue
            if text:
                paragraphs.append(text)
        content = '\n'.join(paragraphs).strip()
        
        if not content: return None
        
        return {
            'Date': pub_date,
            'Newspaper': 'Dina Thanthi',
            'Title': title,
            'URL': url,
            'Category': category,
            'Content': content
        }
    except Exception as e:
        return None

def get_urls_for_date(d, session):
    sitemap_url = f'https://www.dailythanthi.com/sitemap/sitemap-daily-{d.strftime("%Y-%m-%d")}.xml'
    try:
        res = session.get(sitemap_url, timeout=15)
        if res.status_code != 200: return []
        soup = BeautifulSoup(res.text, 'xml') 
        locs = soup.find_all('loc')
        
        valid_urls = []
        for loc in locs:
            url = loc.text
            cat = get_category(url)
            if cat: valid_urls.append((url, cat))
        return valid_urls
    except:
        return []

def main():
    start_date = date(2023, 1, 1)
    end_date = date(2025, 12, 31)
    delta = end_date - start_date
    
    dates = [start_date + timedelta(days=i) for i in range(delta.days + 1)]
    
    csv_file = 'daily_thanthi_2023_to_2025_partial.csv'
    excel_file = 'daily_thanthi_2023_to_2025.xlsx'
    cache_file = 'sitemap_urls_cache.json'
    
    processed_urls = set()
    if os.path.exists(csv_file):
        try:
            df_existing = pd.read_csv(csv_file)
            processed_urls = set(df_existing['URL'].tolist())
            print(f"Loaded {len(processed_urls)} already processed articles from CSV.")
        except: pass
    else:
        pd.DataFrame(columns=['Date', 'Newspaper', 'Title', 'URL', 'Category', 'Content']).to_csv(csv_file, index=False)
    
    session = requests.Session()
    all_tasks = []
    
    if os.path.exists(cache_file):
        print("Found existing sitemap cache. Loading URLs...")
        with open(cache_file, 'r', encoding='utf-8') as f:
            all_cached = json.load(f)
            all_tasks = [[u, c] for u, c in all_cached if u not in processed_urls]
        print(f"Loaded {len(all_tasks)} URLs remaining to fetch from cache.")
    else:
        print("Fetching sitemaps... (This takes a few minutes, but will be cached for next time!)")
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            future_to_date = {executor.submit(get_urls_for_date, d, session): d for d in dates}
            
            completed_sitemaps = 0
            for future in concurrent.futures.as_completed(future_to_date):
                completed_sitemaps += 1
                if completed_sitemaps % 100 == 0:
                    print(f"Fetched {completed_sitemaps}/{len(dates)} sitemaps...")
                
                res = future.result()
                for url, cat in res:
                    all_tasks.append([url, cat])
                    
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(all_tasks, f)
        print(f"Saved {len(all_tasks)} URLs to cache file.")
        
        all_tasks = [[u, c] for u, c in all_tasks if u not in processed_urls]

    print(f"Total URLs left to fetch data for: {len(all_tasks)}")
    if not all_tasks:
        print("Everything is up to date!")
        return
    
    chunk_size = 1000
    lock = threading.Lock()
    
    def process_chunk(chunk):
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as ex:
            f2url = {ex.submit(fetch_article, u, c, session): (u, c) for u, c in chunk}
            for f in concurrent.futures.as_completed(f2url):
                data = f.result()
                if data: results.append(data)
        
        if results:
            df = pd.DataFrame(results)
            with lock:
                df.to_csv(csv_file, mode='a', header=False, index=False)
                
    for i in range(0, len(all_tasks), chunk_size):
        chunk = all_tasks[i:i+chunk_size]
        print(f"Processing chunk {i//chunk_size + 1}/{(len(all_tasks)//chunk_size) + 1} ({len(chunk)} items)...")
        process_chunk(chunk)
        
    print("Scraping completed. Converting to Excel...")
    try:
        final_df = pd.read_csv(csv_file)
        final_df['Date'] = pd.to_datetime(final_df['Date'], errors='coerce')
        final_df = final_df.sort_values(by='Date')
        final_df.to_excel(excel_file, index=False)
        print("Excel file created successfully.")
    except Exception as e:
        print(f"Error converting to excel: {e}")

if __name__ == '__main__':
    main()
