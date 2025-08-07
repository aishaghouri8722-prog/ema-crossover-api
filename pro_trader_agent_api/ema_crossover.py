
from flask import Flask, request, jsonify
import requests
import pandas as pd

app = Flask(__name__)

def get_klines(symbol="BTCUSDT", interval="15m", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    response = requests.get(url)
    data = response.json()
    df = pd.DataFrame(data, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    df['close'] = df['close'].astype(float)
    return df

def check_ema_crossover(df):
    df['ema_20'] = df['close'].ewm(span=20, adjust=False).mean()
    df['ema_200'] = df['close'].ewm(span=200, adjust=False).mean()

    if len(df) < 200:
        return "Not enough data for EMA 200."

    if df['ema_20'].iloc[-2] < df['ema_200'].iloc[-2] and df['ema_20'].iloc[-1] > df['ema_200'].iloc[-1]:
        return "Bullish crossover detected (EMA 20 crossed above EMA 200)."
    elif df['ema_20'].iloc[-2] > df['ema_200'].iloc[-2] and df['ema_20'].iloc[-1] < df['ema_200'].iloc[-1]:
        return "Bearish crossover detected (EMA 20 crossed below EMA 200)."
    else:
        return "No crossover detected."

@app.route('/crossover')
def crossover():
    symbol = request.args.get("symbol", "BTCUSDT")
    interval = request.args.get("interval", "15m")
    try:
        df = get_klines(symbol, interval)
        result = check_ema_crossover(df)
        return jsonify({"symbol": symbol, "interval": interval, "status": result})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
