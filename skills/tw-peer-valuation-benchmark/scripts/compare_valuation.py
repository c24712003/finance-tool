import sys
import json
import pandas as pd

import yfinance as yf

def compare_valuations(symbol, peers=None):
    """
    Real implementation of peer valuation comparison using yfinance.
    Fetches real-time price and financial metrics.
    """

    # Default peers if none provided
    if peers is None:
        peers = ["2481", "3675", "8255"]

    comparison_list = []
    
    # Helper to fetch with fallback
    def get_stock_data(ticker_num):
        suffixes = [".TW", ".TWO"]
        for suffix in suffixes:
            full_ticker = f"{ticker_num}{suffix}"
            try:
                stock = yf.Ticker(full_ticker)
                # fast_info check is cheap
                if stock.fast_info.last_price is not None:
                    return stock, full_ticker
                
                # If fast_info failed, check info as backup before giving up on this suffix
                if stock.info and (stock.info.get('currentPrice') or stock.info.get('previousClose')):
                    return stock, full_ticker
            except Exception:
                continue
        return None, None

    def get_metrics(ticker_raw):
        # If user provided full ticker with suffix, use it.
        # If numeric 4-digit, try TW/TWO.
        stock = None
        final_ticker = ticker_raw
        
        if ticker_raw.isdigit() and len(ticker_raw) == 4:
             stock, final_ticker = get_stock_data(ticker_raw)
             if not stock: 
                 print(f"Could not find data for {ticker_raw} (checked .TW and .TWO)", file=sys.stderr)
                 return None
        else:
             stock = yf.Ticker(ticker_raw)
             final_ticker = ticker_raw

        try:
            info = stock.info
            price = stock.fast_info.last_price
            if price is None:
                price = info.get('currentPrice') or info.get('previousClose')
            
            eps = info.get('trailingEps')
            name = info.get('longName') or final_ticker
            
            pe = info.get('trailingPE')
            if pe is None and price and eps:
                pe = round(price / eps, 2)
            
            peg = info.get('pegRatio')
            
            return {
                "symbol": final_ticker.replace(".TWO", "").replace(".TW", ""), # Return clean symbol for display
                "name": name,
                "price": round(price, 2) if price else None,
                "pe_ratio": round(pe, 2) if pe else None,
                "peg_ratio": round(peg, 2) if peg else None
            }
        except Exception as e:
            print(f"Error processing {final_ticker}: {e}", file=sys.stderr)
            return None

    # Process target
    target_data = get_metrics(symbol)
    if not target_data or not target_data.get('price'):
        return {"error": f"Symbol {symbol} not found or no data available"}
    
    comparison_list.append(target_data)
    
    # Process peers
    for p in peers:
        p_data = get_metrics(p)
        if p_data:
            comparison_list.append(p_data)
            
    df = pd.DataFrame(comparison_list)
    
    # Calculate averages excluding target (using only available peers with valid PE)
    peers_df = df[df['symbol'] != target_data['symbol']]
    peers_with_pe = peers_df[peers_df['pe_ratio'].notna()]
    
    if not peers_with_pe.empty:
        avg_pe = round(peers_with_pe['pe_ratio'].mean(), 2)
    else:
        avg_pe = None
    
    target_pe = target_data['pe_ratio']
    
    result = {
        "target": symbol,
        "comparison": df.replace({float('nan'): None}).to_dict(orient="records"),
        "sector_avg_pe": avg_pe,
        "valuation_status": "Unknown",
        "diff_percent": None
    }

    if target_pe and avg_pe:
        result["valuation_status"] = "Premium" if target_pe > avg_pe else "Discount"
        result["diff_percent"] = round((target_pe - avg_pe) / avg_pe * 100, 2)
        
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python compare_valuation.py <symbol> [peer1] [peer2] ..."}))
        sys.exit(1)
        
    symbol = sys.argv[1]
    peers = sys.argv[2:] if len(sys.argv) > 2 else None
    
    result = compare_valuations(symbol, peers)
    print(json.dumps(result, ensure_ascii=False, indent=2))
