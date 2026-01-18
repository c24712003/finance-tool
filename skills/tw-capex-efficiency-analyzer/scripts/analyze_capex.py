import sys
import pandas as pd
# import requests # Uncomment if fetching real data

def analyze_capex_cycle(stock_id):
    # api_url = "https://api.finmindtrade.com/api/v4/data"
    
    # Mock Data for demonstration as per the conversation example
    # In a real implementation, you would fetch this from an API
    data = {
        "period": ["2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4"],
        "capex_ratio": [15.2, 18.5, 20.1, 19.5, 12.3, 10.1], # CapEx/Revenue %
        "gross_margin": [28.5, 27.2, 26.8, 27.5, 31.2, 33.5] # Gross Margin %
    }
    df = pd.DataFrame(data)

    latest_capex = df['capex_ratio'].iloc[-1]
    prev_capex = df['capex_ratio'].iloc[-2]
    latest_margin = df['gross_margin'].iloc[-1]
    
    status = "Investment"
    # Basic logic to determine phase
    if latest_capex < prev_capex and latest_margin > df['gross_margin'].iloc[-3]:
        status = "Harvesting"
    
    return {
        "stock_id": stock_id,
        "current_phase": status,
        "capex_trend": "Down" if latest_capex < prev_capex else "Up",
        "margin_expansion": "Yes" if latest_margin > df['gross_margin'].iloc[-2] else "No"
    }

if __name__ == "__main__":
    if len(sys.argv) < 1:
        print("Usage: python analyze_capex.py <stock_id>")
        # using a default for testing if none provided, or exit
        # sys.exit(1)
        stock_id = "5425" # Default for testing
    else:
        stock_id = sys.argv[1]
        
    print(analyze_capex_cycle(stock_id))
