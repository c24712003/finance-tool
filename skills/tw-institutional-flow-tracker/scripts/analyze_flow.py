import sys
import pandas as pd
import requests

def get_institutional_data(stock_id, days=10):
    # Note: In a real scenario, you would need a valid API token or a real data source.
    # This URL is from the example provided in the conversation.
    url = "https://api.finmindtrade.com/api/v4/data"
    parameter = {
        "dataset": "InstitutionalInvestorsBuySell",
        "data_id": stock_id,
        "start_date": (pd.Timestamp.now() - pd.Timedelta(days=days*2)).strftime('%Y-%m-%d')
    }
    
    try:
        r = requests.get(url, params=parameter)
        r.raise_for_status()
        data = r.json().get("data", [])
        if not data:
            return {"error": "No data found for the given stock and period."}
            
        df = pd.DataFrame(data)
    except Exception as e:
        return {"error": f"Failed to fetch data: {e}"}
    
    # Filter for Investment Trust (投信)
    # Note: 'name' might vary based on the actual API response, but using 'Investment_Trust' based on conversation.
    # You might need to inspect the API response to get the exact value for Investment Trust.
    it_df = df[df['name'] == 'Investment_Trust'].tail(days)
    
    if it_df.empty:
         return {
            "stock_id": stock_id,
            "consecutive_buying_days": 0,
            "total_net_buy": 0,
            "is_maintained": False,
            "message": "No Investment Trust data found in the recent period."
        }

    # Logic 1: Calculate consecutive buying days
    # buy signals: buy > sell
    buy_signals = (it_df['buy'] > it_df['sell']).astype(int)
    consecutive_days = 0
    for s in reversed(buy_signals.values):
        if s == 1: consecutive_days += 1
        else: break
        
    # Logic 2: Calculate Institutional Cost (VWAP approximation)
    it_net_buy_df = it_df[it_df['buy'] > it_df['sell']]
    # Simple net buy calculation
    total_net_buy = it_df['buy'].sum() - it_df['sell'].sum()
    
    return {
        "stock_id": stock_id,
        "consecutive_buying_days": consecutive_days,
        "total_net_buy": total_net_buy,
        "is_maintained": consecutive_days >= 3
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze_flow.py <stock_id> [days]")
        sys.exit(1)
        
    stock_id = sys.argv[1]
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    result = get_institutional_data(stock_id, days)
    print(result)
