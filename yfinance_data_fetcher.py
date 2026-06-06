import yfinance as yf
from datetime import datetime
import pandas as pd

def fetch_data(ticker, start_date, end_date):
    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        if data.empty:
            print(f"No data fetched for {ticker} between {start_date} and {end_date}. Please check the ticker and date range.")
            return None
        return data
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None

if __name__ == "__main__":
    # Example usage:
    ticker_symbol = "RELIANCE.NS"
    end_date = datetime.now()
    start_date = end_date - pd.DateOffset(months=1)

    df = fetch_data(ticker_symbol, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))

    if df is not None:
        print(df.head())
        df.to_csv(f"{ticker_symbol}_data.csv")
        print(f"Data for {ticker_symbol} saved to {ticker_symbol}_data.csv")
