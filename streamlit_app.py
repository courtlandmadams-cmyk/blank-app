import streamlit as st

st.title("streamlit")
import requests
import pandas as pd

# --- CONFIGURATION ---
API_KEY = 'KJb6mvPGbP5gJSCYuNZPXA'
BASE_URL = 'https://ycharts.com/api/v3'

# Mapping your funds to their appropriate benchmarks for due diligence
# Format: { 'Fund Ticker': 'Benchmark Ticker' }
BENCHMARK_MAP = {
    "IVV": "^SPX",      # S&P 500 (Large Cap Blend)
    "CGGR": "^SPX",     # Growth/Large Cap Proxy
    "PVAL": "^RLV",     # Russell 1000 Value
    "IJH": "^MID",      # S&P MidCap 400
    "GROYX": "^SPX",    # Large Cap Growth Proxy
    "JVMIX": "^MID",    # Mid Cap Proxy
    "CGMM": "^SPX",     # Core Proxy
    "BDFFX": "^BBUSATR", # Bloomberg US Agg (Bond)
    "IJR": "^SML",      # S&P SmallCap 600
    "PMAIX": "^BBUSATR", # Fixed Income Proxy
    "GCIIX": "^MSW",    # MSCI World (Global)
    "PJIO": "^SPX",     # Core Proxy
    "BEXFX": "^MSEMNTR", # MSCI Emerging Markets
    "MADCX": "^RLV",    # Value Proxy
    "EVTR": "^SPX",     # Large Cap Proxy
    "JHCP": "^SPX",     # Core Proxy
    "PAB": "^SPX",      # Core Proxy
    "PUCZX": "^RLV",    # Value Proxy
    "CMNIX": "^SPX",    # Core Proxy
    "PBXIX": "^SPX",    # Core Proxy
    "FRINX": "^SPX",    # Core Proxy
    "CAPIX": "^SPX"     # Core Proxy
}

METRICS = [
    "one_year_total_return",
    "annualized_three_year_total_return",
    "expense_ratio",
    "alpha_3y"
]

def run_benchmark_dd():
    # Combine unique funds and benchmarks into one list for the API
    all_tickers = list(set(list(BENCHMARK_MAP.keys()) + list(BENCHMARK_MAP.values())))
    ticker_str = ",".join(all_tickers)
    metric_str = ",".join(METRICS)
    
    headers = {"X-YCharts-API-Key": API_KEY}
    endpoint = f"{BASE_URL}/securities/data?symbols={ticker_str}&metrics={metric_str}"
    
    try:
        response = requests.get(endpoint, headers=headers)
        response.raise_for_status()
        data = {item['symbol']: item for item in response.json()['results']}
        
        report_rows = []
        for fund, benchmark in BENCHMARK_MAP.items():
            f_data = data.get(fund, {})
            b_data = data.get(benchmark, {})
            
            # Calculate 1Yr Relative Performance (Fund Return - Benchmark Return)
            f_1y = f_data.get('one_year_total_return', 0)
            b_1y = b_data.get('one_year_total_return', 0)
            relative_perf = (f_1y - b_1y) * 100 if f_1y and b_1y else 0
            
            row = {
                'Ticker': fund,
                'Benchmark': benchmark,
                'Fund 1Y Return': f"{f_1y*100:.2f}%" if f_1y else "N/A",
                'BM 1Y Return': f"{b_1y*100:.2f}%" if b_1y else "N/A",
                '+/- vs BM (1Y)': f"{relative_perf:+.2f}%",
                'Exp Ratio': f"{f_data.get('expense_ratio', 0)*100:.2f}%" if f_data.get('expense_ratio') else "N/A",
                'Alpha (3Y)': round(f_data.get('alpha_3y', 0), 2) if f_data.get('alpha_3y') else "N/A"
            }
            report_rows.append(row)
            
        return pd.DataFrame(report_rows)

    except Exception as e:
        print(f"Error: {e}")
        return None

# --- EXECUTION ---
df = run_benchmark_dd()
if df is not None:
    df.sort_values('+/- vs BM (1Y)', ascending=False, inplace=True)
    df.to_excel("Firm_Due_Diligence_with_Benchmarks.xlsx", index=False)
    print("Report generated with benchmark comparison.")
    print(df[['Ticker', 'Benchmark', '+/- vs BM (1Y)', 'Alpha (3Y)']].head())