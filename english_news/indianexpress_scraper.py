import requests
from bs4 import BeautifulSoup
import pandas as pd
import datetime
import os
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

http_session = requests.Session()
adapter = requests.adapters.HTTPAdapter(pool_connections=100, pool_maxsize=100, max_retries=3)
http_session.mount('http://', adapter)
http_session.mount('https://', adapter)

YEARS_TO_SCRAPE = [2023, 2024, 2025]
MAX_URL_WORKERS = 10
MAX_ARTICLE_WORKERS = 50
CHUNK_SIZE = 100
MIN_WORD_COUNT = 100

ILLEGAL_CHARACTERS_RE = re.compile(r'[\000-\010]|[\013-\014]|[\016-\037]')
def clean_for_excel(val):
    if isinstance(val, str):
        return ILLEGAL_CHARACTERS_RE.sub("", val)
    return val

def generate_days_in_year(year):
    start_date = datetime.date(year, 1, 1)
    end_date = datetime.date(year, 12, 31)
    if end_date > datetime.date.today():
        end_date = datetime.date.today()
        
    days = []
    delta = datetime.timedelta(days=1)
    curr_date = start_date
    while curr_date <= end_date:
        days.append(curr_date.strftime('%Y/%m/%d'))
        curr_date += delta
    return days

def fetch_urls_for_day(day_str):
    base_url = f"https://indianexpress.com/archive/{day_str}/"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    try:
        r = http_session.get(base_url, headers=headers, timeout=20)
        if r.status_code == 404: 
            return day_str, []
            
        soup = BeautifulSoup(r.text, 'html.parser')
        
        max_page = 1
        page_links = [a['href'] for a in soup.find_all('a', href=True) if 'page/' in a['href'] and day_str in a['href']]
        for pl in page_links:
            try:
                parts = pl.strip('/').split('/')
                if 'page' in parts:
                    idx = parts.index('page')
                    page_num = int(parts[idx+1])
                    if page_num > max_page:
                        max_page = page_num
            except Exception:
                pass
                
        def extract_links(page_soup):
            links = set()
            allowed_keywords = ['/entertainment/', '/sports/', '/business/', '/political-pulse/', '/elections/', '/politics/']
            for a in page_soup.find_all('a', href=True):
                href = a['href']
                if href.startswith('https://indianexpress.com/') and not '/archive/' in href and not '/subscribe/' in href:
                    if any(kw in href for kw in allowed_keywords):
                        links.add(href)
            return list(links)
            
        article_links = extract_links(soup)
        
        if max_page > 1:
            for p in range(2, max_page + 1):
                page_url = f"{base_url}page/{p}/"
                pr = http_session.get(page_url, headers=headers, timeout=20)
                if pr.status_code == 200:
                    psoup = BeautifulSoup(pr.text, 'html.parser')
                    article_links.extend(extract_links(psoup))
                    
        return day_str, list(set(article_links))
    except Exception as e:
        print(f"Error fetching day {day_str}: {e}")
        return day_str, None

def extract_article_data(url):
    try:
        r = http_session.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=20)
        if r.status_code != 200:
            return None
            
        soup = BeautifulSoup(r.text, 'html.parser')
        
        title_tag = soup.find('h1')
        title = title_tag.text.strip() if title_tag else "No Title"
        
        date_tag = soup.find('meta', itemprop='datePublished')
        date = date_tag['content'] if date_tag else "No Date"
        
        cat_tag = soup.find('meta', attrs={'name': 'parsely-section'})
        category = cat_tag['content'] if cat_tag and cat_tag.get('content') else None
        
        if not category:
            for kw in ['entertainment', 'sports', 'business', 'political-pulse', 'elections', 'politics']:
                if f"/{kw}/" in url:
                    category = 'Politics' if kw == 'political-pulse' else kw.capitalize()
                    break
            if not category:
                parts = url.strip('/').split('/')
                if 'article' in parts and parts.index('article') + 1 < len(parts):
                    category = parts[parts.index('article') + 1].capitalize()
                else:
                    category = "No Category"
        
        content = ""
        story_div = soup.find('div', class_='story_details') or soup.find('div', id='pcl-full-content')
        if story_div:
            paras = story_div.find_all('p')
            content = " ".join([p.text.strip() for p in paras])
            
        if not content or len(content.split()) < MIN_WORD_COUNT:
            return None
            
        return {
            'Date': clean_for_excel(date),
            'Newspaper': 'The Indian Express',
            'Title': clean_for_excel(title),
            'URL': url,
            'Category': clean_for_excel(category),
            'Content': clean_for_excel(content)
        }
    except Exception as e:
        return None

def process_year(year):
    print(f"\n{'='*40}\nProcessing Year: {year}\n{'='*40}")
    state_file = f'ie_state_{year}.json'
    csv_file = f'ie_archive_{year}.csv'
    excel_file = f'ie_archive_{year}.xlsx'
    
    state = {'days_fetched': [], 'urls_to_scrape': [], 'failed_urls': []}
    if os.path.exists(state_file):
        with open(state_file, 'r') as f:
            state = json.load(f)
            if 'failed_urls' not in state:
                state['failed_urls'] = []
            
    all_days = generate_days_in_year(year)
    days_to_fetch = [d for d in all_days if d not in state['days_fetched']]
    
    if days_to_fetch:
        print(f"Starting multithreaded URL fetching for {len(days_to_fetch)} days in {year}...")
        with ThreadPoolExecutor(max_workers=MAX_URL_WORKERS) as executor:
            future_to_day = {executor.submit(fetch_urls_for_day, day): day for day in days_to_fetch}
            for future in as_completed(future_to_day):
                day = future_to_day[future]
                try:
                    result_day, links = future.result()
                    if links is not None:
                        state['urls_to_scrape'].extend(links)
                        state['days_fetched'].append(result_day)
                        with open(state_file, 'w') as f:
                            json.load(f, state) if False else json.dump(state, f)
                        print(f"Fetched {len(links)} URLs from {result_day}")
                except Exception as e:
                    print(f"Exception during URL fetch for {day}: {e}")
                    
        state['urls_to_scrape'] = list(set(state['urls_to_scrape']))
        with open(state_file, 'w') as f:
            json.dump(state, f)
            
    print(f"Total articles pending scraping for {year}: {len(state['urls_to_scrape'])}")
    
    if not state['urls_to_scrape']:
        print(f"No URLs to scrape for {year}.")
    else:
        print(f"Starting multithreaded article extraction for {year}...")
        
        already_scraped = set()
        if os.path.exists(csv_file):
            try:
                df_existing = pd.read_csv(csv_file, on_bad_lines='skip')
                already_scraped = set(df_existing['URL'].tolist())
            except Exception:
                pass
                
        failed_scraped = set(state.get('failed_urls', []))
                
        allowed_kws = ['/entertainment/', '/sports/', '/business/', '/political-pulse/', '/elections/', '/politics/']
        urls_to_process = [
            u for u in state['urls_to_scrape'] 
            if u not in already_scraped and u not in failed_scraped and any(kw in u for kw in allowed_kws)
        ]
        print(f"Articles left to process (ignoring already scraped): {len(urls_to_process)}")
        
        for i in range(0, len(urls_to_process), CHUNK_SIZE):
            chunk = urls_to_process[i:i+CHUNK_SIZE]
            chunk_results = []
            print(f"Processing chunk {i//CHUNK_SIZE + 1}/{(len(urls_to_process)-1)//CHUNK_SIZE + 1} ({len(chunk)} articles)...")
            
            with ThreadPoolExecutor(max_workers=MAX_ARTICLE_WORKERS) as executor:
                futures = {executor.submit(extract_article_data, url): url for url in chunk}
                for future in as_completed(futures):
                    url = futures[future]
                    data = future.result()
                    if data:
                        chunk_results.append(data)
                    else:
                        failed_scraped.add(url)
                        
            state['failed_urls'] = list(failed_scraped)
            with open(state_file, 'w') as f:
                json.dump(state, f)
                        
            if chunk_results:
                df_chunk = pd.DataFrame(chunk_results)
                df_chunk.to_csv(csv_file, mode='a', header=not os.path.exists(csv_file), index=False)
                
            time.sleep(0.1)
            
    print(f"Scraping completed for {year}. Converting CSV to Excel...")
    try:
        if os.path.exists(csv_file):
            df_final = pd.read_csv(csv_file)
            print(f"Read {len(df_final)} rows from CSV. Saving to Excel (this might take a minute)...")
            df_final.to_excel(excel_file, index=False, engine='openpyxl')
            print(f"Excel file {excel_file} created successfully for {year}.")
        else:
            print(f"No CSV found for {year} to convert.")
    except Exception as e:
        print(f"Error converting to Excel for {year}: {e}")

if __name__ == '__main__':
    for y in YEARS_TO_SCRAPE:
        process_year(y)
    print("\nAll years processed successfully!")
