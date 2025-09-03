import yfinance as yf
import datetime
import warnings

# Suppress all warnings (like FutureWarning)
warnings.filterwarnings("ignore")

# List of tickers to check
symbols = ['AAPL', 'MSFT', 'NVDA']

print("Bot started...\n")

for symbol in symbols:
    print(f"Checking {symbol}...")

    try:
        # Download daily data for the past year
        data = yf.download(symbol, period="1y", interval="1d", progress=False)

        # Ensure we have enough data
        if data is None or data.empty or 'Close' not in data.columns:
            print(f"Not enough data for {symbol}. Skipping.\n")
            continue

        # Calculate 50-day and 200-day moving averages
        data['50_MA'] = data['Close'].rolling(window=50).mean()
        data['200_MA'] = data['Close'].rolling(window=200).mean()

        # Check for a golden cross (50_MA crossing above 200_MA)
        if (
            data['50_MA'].iloc[-2] < data['200_MA'].iloc[-2] and
            data['50_MA'].iloc[-1] > data['200_MA'].iloc[-1]
        ):
            print(f"💰 BUY SIGNAL: {symbol} has a Golden Cross.\n")
        else:
            print(f"No signal for {symbol}.\n")

    except Exception as e:
        print(f"Error with {symbol}: {e}\n")

print("Scan complete.")
