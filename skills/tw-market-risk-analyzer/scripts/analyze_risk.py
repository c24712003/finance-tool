import sys
import json
import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

def get_margin_balance():
    """
    Fetches margin balance data from TWSE.
    Note: TWSE API might have rate limits or change structure.
    Returns: Total Margin Balance (in hundred millions TWD) or None if failed.
    """
    try:
        # TWSE RWD API for Margin Balance
        url = "https://www.twse.com.tw/rwd/en/marginTrading/marginBalance"
        # We don't always need params for the latest day, usually it returns the latest available data
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Usually the rows are by stock, but sometimes there's a summary or we need to sum it up?
                # Actually, https://www.twse.com.tw/rwd/en/marginTrading/marginBalance returns stock-level data.
                # For TOTAL market margin, we should look for "Margin Balance" summary page or sum it up.
                # Let's try to fetch the market summary instead if possible?
                # Alternative: Use a static scrape or just sum the first page if it's paginated? 
                # TWSE 'MI_MARGN' is the specific datatable.
                
                # Let's switch to a simpler approach for now: return None and note it as TODO
                # Real-time full market margin is heavy to compute stock-by-stock here without a proper DB.
                # Use a specific summary endpoint if found. 
                # For this MVP, let's skip live margin scraping to ensure stability, 
                # or just use a placeholder if we can't find a reliable single-call summary.
                pass
        return None
    except Exception as e:
        return None

def analyze_risk():
    report = {
        "timestamp": datetime.now().isoformat(),
        "risk_level": "Unknown",
        "indicators": {},
        "summary": []
    }
    
    # 1. Fetch Market Data (yfinance)
    tickers = {
        "VIX": "^VIX",
        "US10Y": "^TNX",
        "TWII": "^TWII",
        "USD_TWD": "TWD=X" # or UDSTWD=X
    }
    
    try:
        data = yf.download(list(tickers.values()), period="5d", progress=False)['Close']
        latest_data = data.iloc[-1]
        prev_data = data.iloc[-2]
    except Exception as e:
        return {"error": f"Failed to fetch market data: {str(e)}"}

    # Extract values
    vix = latest_data.get(tickers["VIX"])
    us10y = latest_data.get(tickers["US10Y"])
    twii = latest_data.get(tickers["TWII"])
    usd_twd = latest_data.get(tickers["USD_TWD"])

    # Indicators logic
    risk_score = 0
    reasons = []

    # -- VIX Analysis --
    if pd.notna(vix):
        report["indicators"]["VIX"] = round(vix, 2)
        if vix > 30:
            risk_score += 3
            reasons.append("VIX Index extremely high (>30), market panic indicated.")
        elif vix > 20:
            risk_score += 1
            reasons.append("VIX Index elevated (>20), caution advised.")
        else:
            reasons.append("VIX Index stable.")

    # -- US 10Y Yield Analysis --
    if pd.notna(us10y):
        report["indicators"]["US10Y"] = round(us10y, 3)
        if us10y > 4.5:
            risk_score += 1
            reasons.append("US 10Y Yield high (>4.5%), viewing pressure on equity valuations.")
        
        # Check trend
        prev_us10y = prev_data.get(tickers["US10Y"])
        if pd.notna(prev_us10y) and us10y > prev_us10y * 1.05: # 5% jump
             risk_score += 1
             reasons.append("US 10Y Yield spiking fast.")

    # -- FX Analysis (USD/TWD) --
    if pd.notna(usd_twd):
        report["indicators"]["USD_TWD"] = round(usd_twd, 3)
        prev_twd = prev_data.get(tickers["USD_TWD"])
        if pd.notna(prev_twd):
            if usd_twd > prev_twd:
                change_pct = (usd_twd - prev_twd) / prev_twd
                if change_pct > 0.005: # 0.5% depreciation in a day/short period is significant
                    risk_score += 1
                    reasons.append("TWD depreciating significantly, potential capital outflow.")

    # -- TWII Trend --
    if pd.notna(twii):
        report["indicators"]["TWII"] = round(twii, 0)
        # Simple MA check if we had more history, for now just check short term direction?
        # Let's skip complex technicals for this lightweight script
        pass

    # -- Final Assessment --
    if risk_score >= 3:
        report["risk_level"] = "High"
    elif risk_score >= 1:
        report["risk_level"] = "Moderate"
    else:
        report["risk_level"] = "Low"
        
    report["summary"] = reasons
    return report

if __name__ == "__main__":
    result = analyze_risk()
    print(json.dumps(result, ensure_ascii=False, indent=2))
