import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import time

SYMBOL = "XAUUSD"
M1 = mt5.TIMEFRAME_M1
M5 = mt5.TIMEFRAME_M5

SL_PIPS = 250
TP_PIPS = 350

# ======================================
# CONNECT MT5
# ======================================

if not mt5.initialize():
    print("MT5 initialization failed")
    quit()

symbol_info = mt5.symbol_info(SYMBOL)
POINT = symbol_info.point

# ======================================
# DOWNLOAD DATA
# ======================================

def get_data(symbol, timeframe, bars):

    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)

    df = pd.DataFrame(rates)

    df['time'] = pd.to_datetime(df['time'], unit='s')

    return df

# ======================================
# INDICATORS
# ======================================

def add_indicators(df):

    df = df.copy()

    # Bollinger
    df["ma20"] = df["close"].rolling(20).mean()
    df["std"] = df["close"].rolling(20).std()

    df["bb_upper"] = df["ma20"] + 2 * df["std"]
    df["bb_lower"] = df["ma20"] - 2 * df["std"]

    # RSI
    delta = df["close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / (avg_loss + 1e-9)

    df["rsi"] = 100 - (100/(1+rs))

    # ATR
    df["tr"] = np.maximum(
        df["high"] - df["low"],
        np.maximum(
            abs(df["high"] - df["close"].shift()),
            abs(df["low"] - df["close"].shift())
        )
    )

    df["atr"] = df["tr"].rolling(14).mean()

    return df

# ======================================
# TREND FILTER M5
# ======================================

def get_trend(df_m5, t):

    df = df_m5[df_m5["time"] <= t]

    if len(df) < 200:
        return None

    df = df.copy()

    df["ema200"] = df["close"].ewm(span=200).mean()

    last = df.iloc[-1]

    if last["close"] > last["ema200"]:
        return "UP"

    if last["close"] < last["ema200"]:
        return "DOWN"

    return None

# ======================================
# SIGNAL
# ======================================

def generate_signal(df, i, trend):

    curr = df.iloc[i]
    prev = df.iloc[i-1]

    if curr["atr"] < 0.15:
        return None

    # BUY
    if trend == "UP":

        if (
            prev["close"] < prev["bb_lower"] and
            curr["close"] > curr["bb_lower"] and
            curr["rsi"] < 40 and
            curr["close"] > curr["open"]
        ):
            return "BUY"

    # SELL
    if trend == "DOWN":

        if (
            prev["close"] > prev["bb_upper"] and
            curr["close"] < curr["bb_upper"] and
            curr["rsi"] > 60 and
            curr["close"] < curr["open"]
        ):
            return "SELL"

    return None

# ======================================
# BACKTEST ENGINE
# ======================================

def backtest(df_m1, df_m5):

    trades = 0
    wins = 0
    losses = 0
    breakeven = 0
    balance = 0

    for i in range(50, len(df_m1)-60):

        t = df_m1.iloc[i]["time"]

        # session filter
        if not (time(13,0) <= t.time() <= time(23,0)):
            continue

        trend = get_trend(df_m5, t)

        if trend is None:
            continue

        sig = generate_signal(df_m1, i, trend)

        if sig is None:
            continue

        entry = df_m1.iloc[i]["close"]

        if sig == "BUY":

            sl = entry - SL_PIPS * POINT
            tp = entry + TP_PIPS * POINT

        else:

            sl = entry + SL_PIPS * POINT
            tp = entry - TP_PIPS * POINT

        trades += 1

        result = None

        for j in range(i+1, i+60):

            high = df_m1.iloc[j]["high"]
            low = df_m1.iloc[j]["low"]

            if sig == "BUY":

                if low <= sl:
                    losses += 1
                    balance -= 1
                    result = "LOSS"
                    break

                if high >= tp:
                    wins += 1
                    balance += 1
                    result = "WIN"
                    break

            if sig == "SELL":

                if high >= sl:
                    losses += 1
                    balance -= 1
                    result = "LOSS"
                    break

                if low <= tp:
                    wins += 1
                    balance += 1
                    result = "WIN"
                    break

        if result is None:
            breakeven += 1

    winrate = (wins / trades * 100) if trades else 0

    print("\n===== BACKTEST RESULT =====")
    print("Total Trades :", trades)
    print("Wins :", wins)
    print("Losses :", losses)
    print("BreakEven :", breakeven)
    print("Winrate :", round(winrate,2), "%")
    print("Balance :", balance)

# ======================================
# RUN
# ======================================

print("Downloading data...")

df_m1 = get_data(SYMBOL, M1, 50000)
df_m5 = get_data(SYMBOL, M5, 10000)

df_m1 = add_indicators(df_m1)

print("Running backtest...")

backtest(df_m1, df_m5)

mt5.shutdown()