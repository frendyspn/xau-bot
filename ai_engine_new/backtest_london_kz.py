import MetaTrader5 as mt5
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

SYMBOL = "XAUUSDu"
TIMEFRAME = mt5.TIMEFRAME_M5

INITIAL_BALANCE = 10000
RISK_PER_TRADE = 0.01

ASIAN_START = "03:00"
ASIAN_END = "09:00"

LONDON_START = "10:00"
LONDON_END = "13:00"

RR = 2
RISK_BUFFER = 1
MIN_ASIAN_RANGE = 4


# ================================
# CONNECT MT5
# ================================
def connect_mt5():

    if not mt5.initialize():
        print("MT5 init failed")
        quit()

    if not mt5.symbol_select(SYMBOL, True):
        print("Symbol not available")
        quit()

    print("MT5 connected")


# ================================
# LOAD DATA
# ================================
def load_data(start, end):

    rates = mt5.copy_rates_range(
        SYMBOL,
        TIMEFRAME,
        start,
        end
    )

    if rates is None or len(rates) == 0:
        print("No historical data received from MT5")
        return None

    df = pd.DataFrame(rates)

    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)

    return df


# ================================
# SESSION FILTER
# ================================
def london_session(time):

    start = datetime.strptime(LONDON_START, "%H:%M").time()
    end = datetime.strptime(LONDON_END, "%H:%M").time()

    return start <= time <= end


# ================================
# HTF TREND BIAS
# ================================
def htf_bias(df):

    ma50 = df.close.rolling(50).mean().iloc[-1]
    price = df.close.iloc[-1]

    if price > ma50:
        return "bullish"

    return "bearish"


# ================================
# ASIAN RANGE
# ================================
def get_asian_range(df):

    asian = df.between_time(ASIAN_START, ASIAN_END)

    if len(asian) < 10:
        return None, None

    high = asian.high.max()
    low = asian.low.min()

    if (high - low) < MIN_ASIAN_RANGE:
        return None, None

    return high, low


# ================================
# LIQUIDITY SWEEP
# ================================
def detect_liquidity_sweep(prev, asian_high, asian_low):

    if prev.high > asian_high and prev.close < asian_high:
        return "sweep_high"

    if prev.low < asian_low and prev.close > asian_low:
        return "sweep_low"

    return None


# ================================
# FVG + DISPLACEMENT
# ================================
def detect_fvg(df):

    if len(df) < 3:
        return None

    c1 = df.iloc[-3]
    c2 = df.iloc[-2]
    c3 = df.iloc[-1]

    body = abs(c2.close - c2.open)

    avg_range = (df.high - df.low).rolling(20).mean().iloc[-1]

    if body < avg_range:
        return None

    if c1.high < c3.low:
        return "bullish"

    if c1.low > c3.high:
        return "bearish"

    return None


# ================================
# STRATEGY
# ================================
def strategy(data):

    asian_high, asian_low = get_asian_range(data)

    if asian_high is None:
        return None

    bias = htf_bias(data)

    last = data.iloc[-1]
    prev = data.iloc[-2]

    sweep = detect_liquidity_sweep(prev, asian_high, asian_low)

    fvg = detect_fvg(data)

    entry = last.close

    # SELL SETUP
    if sweep == "sweep_high" and fvg == "bearish" and bias == "bearish":

        sl = prev.high + RISK_BUFFER
        risk = abs(entry - sl)
        tp = entry - (risk * RR)

        return ("sell", entry, sl, tp)

    # BUY SETUP
    if sweep == "sweep_low" and fvg == "bullish" and bias == "bullish":

        sl = prev.low - RISK_BUFFER
        risk = abs(entry - sl)
        tp = entry + (risk * RR)

        return ("buy", entry, sl, tp)

    return None


# ================================
# BACKTEST ENGINE
# ================================
def run_backtest(df):

    balance = INITIAL_BALANCE
    equity = []
    trades = []

    last_trade_day = None

    for i in range(200, len(df)-30):

        data = df.iloc[:i]

        current_time = data.index[-1]

        if not london_session(current_time.time()):
            equity.append(balance)
            continue

        # 1 TRADE PER DAY
        if last_trade_day == current_time.date():
            equity.append(balance)
            continue

        signal = strategy(data)

        if signal is None:
            equity.append(balance)
            continue

        order_type, entry, sl, tp = signal

        risk_amount = balance * RISK_PER_TRADE

        future = df.iloc[i:i+30]

        result = None

        for _, row in future.iterrows():

            if order_type == "buy":

                if row.low <= sl:
                    result = -risk_amount
                    break

                if row.high >= tp:
                    result = risk_amount * RR
                    break

            else:

                if row.high >= sl:
                    result = -risk_amount
                    break

                if row.low <= tp:
                    result = risk_amount * RR
                    break

        if result is not None:

            balance += result
            trades.append(result)

            last_trade_day = current_time.date()

        equity.append(balance)

    return equity, trades


# ================================
# STATISTICS
# ================================
def statistics(trades):

    if len(trades) == 0:
        return {"trades":0}

    trades = np.array(trades)

    wins = trades[trades > 0]
    losses = trades[trades < 0]

    winrate = len(wins) / len(trades) * 100

    if len(losses) == 0:
        profit_factor = np.inf
    else:
        profit_factor = abs(wins.sum() / losses.sum())

    expectancy = trades.mean()

    return {
        "trades": len(trades),
        "winrate": round(winrate,2),
        "profit_factor": round(profit_factor,2),
        "expectancy": round(expectancy,2)
    }


# ================================
# EQUITY CURVE
# ================================
def plot_equity(equity):

    plt.figure(figsize=(10,5))
    plt.plot(equity)
    plt.title("Equity Curve")
    plt.xlabel("Time")
    plt.ylabel("Balance")
    plt.show()


# ================================
# MAIN
# ================================
if __name__ == "__main__":

    connect_mt5()

    df = load_data(
        datetime(2025,5,1),
        datetime(2026,3,1)
    )

    if df is None:
        print("Backtest cancelled - no data")
        quit()

    equity, trades = run_backtest(df)

    stats = statistics(trades)

    print("\nBacktest Results")
    print(stats)

    plot_equity(equity)