import sys
import json

from duckduckgo_search import DDGS

def search_supply_chain(symbol, keywords):
    """
    Real implementation of supply chain intelligence search using DuckDuckGo.
    Searches for news and articles combining the symbol and keywords.
    """
    
    results = []
    
    # Construct a search query
    # If keywords are provided, use them. Otherwise just search generic "supply chain"
    if keywords:
        query_keywords = " ".join(keywords)
        query = f"{symbol} supply chain {query_keywords}"
    else:
        query = f"{symbol} supply chain intelligence"
        
    print(f"Searching for: {query}...", file=sys.stderr)
    
    try:
        with DDGS() as ddgs:
            # Search for news/text results. Limiting to 5 results for brevity.
            search_results = list(ddgs.text(query, max_results=5))
            
            for r in search_results:
                results.append({
                    "title": r.get('title'),
                    "link": r.get('href'),
                    "snippet": r.get('body')
                })
                
    except Exception as e:
        return {
            "symbol": symbol,
            "error": str(e),
            "status": "Search failed"
        }

    return {
        "symbol": symbol,
        "found_keywords": keywords,
        "related_intel": results if results else ["No recent online intelligence found matching criteria."]
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python search_supply_chain.py <symbol> [keyword1] [keyword2] ..."}))
        sys.exit(1)
        
    symbol = sys.argv[1]
    keywords = sys.argv[2:] if len(sys.argv) > 2 else []
    
    result = search_supply_chain(symbol, keywords)
    print(json.dumps(result, ensure_ascii=False, indent=2))
