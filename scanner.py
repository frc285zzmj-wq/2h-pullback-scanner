import requests, yfinance as yf, pandas as pd

NTFY_TOPIC = "ohio-2h-alerts-991"

STOCKS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "TSLA", "AVGO", "LLY", "JPM",
    "WMT", "UNH", "XOM", "V", "MA", "ORCL", "COST", "HD", "PG", "NFLX",
    "JNJ", "BAC", "ABBV", "CRM", "AMD", "CVX", "KO", "MRK", "PEP", "TMO",
    "ADBE", "WFC", "LIN", "ACN", "MCD", "CSCO", "ABT", "GE", "DHR", "INTU",
    "QCOM", "TXN", "AMGN", "PM", "ISRG", "IBM", "NOW", "CAT", "VZ", "GS",
    "DIS", "UBER", "SPGI", "RTX", "NEE", "PFE", "LOW", "HON", "UNP", "BKNG",
    "T", "AMAT", "BLK", "SYK", "ELV", "C", "TJX", "BSX", "VRTX", "PANW",
    "ETN", "LMT", "ADP", "MDT", "CB", "MU", "GILD", "FI", "SBUX", "BMY",
    "DE", "MMC", "ADI", "PLD", "ANET", "CRWD", "SHOP", "MELI", "MRVL", "DDOG",
    "ABNB", "PLTR", "SNOW", "ARM", "COIN", "MSTR", "HOOD", "SOFI", "RIVN", "DKNG"
]

CRYPTOS = [
    "BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "BNB-USD", "DOGE-USD", "ADA-USD",
    "TRX-USD", "AVAX-USD", "SHIB-USD", "LINK-USD", "DOT-USD", "BCH-USD", "NEAR-USD",
    "LTC-USD", "ICP-USD", "RENDER-USD", "FET-USD", "ETC-USD", "ATOM-USD", "XLM-USD",
    "OP-USD", "FIL-USD", "HBAR-USD", "VET-USD", "INJ-USD", "MKR-USD", "AAVE-USD",
    "ALGO-USD", "THETA-USD", "FTM-USD", "SEI-USD", "RUNE-USD", "FLOW-USD", "AXS-USD"
]

def check(ticker, is_crypto):
    try:
        df = yf.download(ticker, period="60d", interval="1h", progress=False)
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        h2 = df.resample("2h").agg({"High": "max", "Low": "min", "Close": "last"}).dropna()
        ema21 = h2["Close"].ewm(span=21, adjust=False).mean().iloc[-1]
        price = float(h2["Close"].iloc[-1])
        prev_day = float(yf.download(ticker, period="5d", interval="1d", progress=False)["Close"].iloc[-2])
        day_chg = ((price - prev_day) / prev_day) * 100
        if (not is_crypto and price <= 5) or day_chg >= 0: return None
        high = float(h2["High"].tail(120).max())
        low = float(h2["Low"].tail(120).min())
        drop = ((price - high) / high) * 100
        in_zone = (-22 <= drop <= -10) if is_crypto else (-14 <= drop <= -7)
        fib = high - (0.382 if is_crypto else 0.50) * (high - low)
        if in_zone and abs(price - ema21)/ema21 <= 0.02 and abs(price - fib)/fib <= 0.02:
            return f"{ticker}: ${price:,.2f} ({day_chg:.1f}% today) | Drop: {drop:.1f}% | EMA21: ${ema21:,.2f} | Fib: ${fib:,.2f}"
    except:
        return None

hits = [m for s in STOCKS if (m := check(s, False))] + [m for c in CRYPTOS if (m := check(c, True))]
msg = "\n".join(hits) if hits else "Scan active: 0 exact 2H matches right now."
url = "/".join(["https:/", "ntfy.sh", NTFY_TOPIC.strip()])
requests.post(url, data=msg.encode("utf-8"), headers={"Title": "2H Scanner Update"})


