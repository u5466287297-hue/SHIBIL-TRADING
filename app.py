from flask import Flask, render_template, request
import pandas as pd
import ta
import yfinance as yf

app = Flask(__name__)

def get_signals(symbol="EURUSD=X", interval="1m", period="1d"):
    data = yf.download(tickers=symbol, interval=interval, period=period)
    if data.empty:
        return None, None, None

    data['EMA'] = ta.trend.ema_indicator(data['Close'], window=9)
    data['RSI'] = ta.momentum.rsi(data['Close'], window=14)
    data['ATR'] = ta.volatility.average_true_range(data['High'], data['Low'], data['Close'], window=14)

    latest = data.iloc[-1]
    signal = None
    if latest['Close'] > latest['EMA'] and latest['RSI'] < 70:
        signal = "BUY"
    elif latest['Close'] < latest['EMA'] and latest['RSI'] > 30:
        signal = "SELL"

    return signal, latest['Close'], latest['RSI']

@app.route("/")
def index():
    symbol = request.args.get("symbol", "EURUSD=X")
    signal, price, rsi = get_signals(symbol)
    return render_template("index.html", signal=signal, price=price, rsi=rsi, symbol=symbol)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
