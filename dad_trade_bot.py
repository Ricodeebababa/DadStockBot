import time
import yfinance as yf
import datetime
import requests

# === CONFIG ===
DISCORD_WEBHOOK_URL = 'https://discord.com/api/webhooks/your_webhook_url_here'  # <-- replace this with your real webhook

stocks = ['AAPL', 'MSFT', 'NVDA', 'AMD', 'TSLA']
interval = 300  # in seconds (5 minutes)

# === DISCORD FUNCTION ===
def send_to_discord(message):
    data = {"content": message}
    try:
        response = requests.post(DISCORD_WEBHOOK_URL, json=data)
        if response.status_code != 204:
            print(f"Discord error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to send to Discord: {e}")

# === TRADE SIGNAL FUNCTION ===
def get_trade_signal(symbol):
    try:
        data = yf.download(symbol, period='2d', interval='1d', progress=False)

        if data.empty or len(data) < 1:
            return f"{symbol}: No data available."

        latest_open = float(data['Open'].iloc[-1])
        latest_close = float(data['Close'].iloc[-1])

        if latest_close > latest_open:
            return f"{symbol}: BUY (Close {latest_close:.2f} > Open {latest_open:.2f})"
        elif latest_close < latest_open:
            return f"{symbol}: SELL (Close {latest_close:.2f} < Open {latest_open:.2f})"
        else:
            return f"{symbol}: HOLD (Close == Open {latest_close:.2f})"

    except Exception as e:
        return f"{symbol}: ERROR - {str(e)}"

# === MAIN LOOP ===
def main():
    while True:
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        header = f"[{now}] Scanning..."
        print(header)
        send_to_discord(header)

        for stock in stocks:
            result = get_trade_signal(stock)
            print(result)
            send_to_discord(result)

        print(f"\nWaiting {interval} seconds...\n")
        time.sleep(interval)

if __name__ == "__main__":
    main()
