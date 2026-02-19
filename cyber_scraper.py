import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def scrape_wikipedia_recursive(start_url, target_rows=1100):
    all_data = []
    urls_to_visit = [start_url]
    visited_urls = set()
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) NewsScraper/1.0'}

    print(f"--- بدء الزحف في ويكيبيديا للوصول إلى {target_rows} سطر ---")

    while len(all_data) < target_rows and urls_to_visit:
        current_url = urls_to_visit.pop(0)
        if current_url in visited_urls: 
            continue
        
        try:
            response = requests.get(current_url, headers=headers)
            if response.status_code != 200: 
                continue
            
            soup = BeautifulSoup(response.content, 'html.parser')
            visited_urls.add(current_url)
            
            title = soup.find('h1', id='firstHeading').get_text()
            paragraphs = soup.find_all('p')
            
            for p in paragraphs:
                text = p.get_text().strip()
                if len(text) > 50:
                    all_data.append({
                        'Source_Title': title,
                        'Content': text,
                        'URL': current_url
                    })
                
                if len(all_data) >= target_rows: 
                    break
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if href.startswith('/wiki/') and ':' not in href:
                    full_url = "https://en.wikipedia.org" + href
                    if full_url not in visited_urls:
                        urls_to_visit.append(full_url)
            
            print(f"تم جمع {len(all_data)} سطر من: {title}")
            time.sleep(0.1)

        except Exception as e:
            print(f"خطأ في {current_url}: {e}")

    df = pd.DataFrame(all_data)
    df.to_csv('wikipedia_tech_data.csv', index=False, encoding='utf-16')
    print(f"\nتم الانتهاء! الملف جاهز بـ {len(df)} سطر.")

scrape_wikipedia_recursive("https://en.wikipedia.org/wiki/Internet_of_things")
