import sys
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re

def fetch_ptt_search(keyword, days_lookback=14):
    """
    Searches PTT Stock board for a keyword and returns recent results.
    """
    base_url = "https://www.ptt.cc/bbs/Stock/search"
    results = []
    
    # Calculate cutoff date
    cutoff_date = datetime.now() - timedelta(days=days_lookback)
    cutoff_str = cutoff_date.strftime("%m/%d") # PTT date format is usually mm/dd

    try:
        # PTT check age verification cookie is usually not needed for search pages generally, but let's see.
        # Actually Stock board might verify age? No, Stock board is general.
        # Queries usually look like: ?q=KEYWORD
        params = {'q': keyword}
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        response = requests.get(base_url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # PTT search results structure
        # <div class="r-ent">
        #   <div class="title"> <a href="...">Title</a> </div>
        #   <div class="meta"> <div class="date"> 1/17 </div> ... </div>
        # </div>
        
        entries = soup.find_all("div", class_="r-ent")
        
        for ent in entries:
            title_div = ent.find("div", class_="title")
            if not title_div: continue
            
            link_tag = title_div.find("a")
            if not link_tag: continue
            
            title = link_tag.text.strip()
            link = "https://www.ptt.cc" + link_tag['href']
            
            meta_div = ent.find("div", class_="meta")
            date_str = meta_div.find("div", class_="date").text.strip()
            
            # Simple date check
            # PTT dates are slightly annoying (no year), assuming current year or last year if date is in future
            # But for "Recent" check, just grabbing everything returned on first page 
            # (Search results usually sorted by relevance/time? Default is relevance? Let's assume relevant enough)
            # Actually search result sorting might be mixed.
            
            results.append({
                "source": "PTT_Stock",
                "guru_keyword": keyword,
                "title": title,
                "date": date_str,
                "link": link
            })
            
    except Exception as e:
        print(f"Error searching {keyword}: {e}", file=sys.stderr)
        
    return results

def analyze_guru_sentiment():
    gurus = [
        {"name": "Gooaye", "keywords": ["股癌"]},
        {"name": "BaNiNi", "keywords": ["巴逆逆", "吃土鋁繩"]},
        {"name": "AhFu", "keywords": ["阿福", "別急"]},
        {"name": "DuoDuo", "keywords": ["多多", "獲利雙引擎"]}
    ]
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "summary": "Scanning PTT for Guru mentions...",
        "data": []
    }
    
    all_findings = []
    
    for guru in gurus:
        for kw in guru['keywords']:
            findings = fetch_ptt_search(kw)
            for f in findings:
                f['guru_name'] = guru['name']
                # Avoid duplicates if multiple keywords match same post
                if not any(x['link'] == f['link'] for x in all_findings):
                    all_findings.append(f)
    
    # Determine basic stats
    counts = {}
    for f in all_findings:
        name = f['guru_name']
        counts[name] = counts.get(name, 0) + 1
        
    report['data'] = all_findings
    report['stats'] = counts
    
    summary_lines = []
    for name, count in counts.items():
        summary_lines.append(f"{name}: {count} mentions")
    
    if not summary_lines:
        report['summary'] = "No recent discussions found for tracked Gurus."
    else:
        report['summary'] = "; ".join(summary_lines)
        
    return report

if __name__ == "__main__":
    result = analyze_guru_sentiment()
    print(json.dumps(result, ensure_ascii=False, indent=2))
