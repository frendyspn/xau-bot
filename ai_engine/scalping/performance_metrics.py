import numpy as np


def calculate_metrics(trades, initial_capital=0.0):

    if not trades:
        return {
            "total_trades": 0,
            "winrate": 0,
            "profit_factor": 0,
            "max_drawdown": 0,
            "net_profit": 0,
            "initial_capital": initial_capital,
            "final_balance": initial_capital
        }

    profits = np.array([t["profit"] for t in trades])

    wins = profits[profits > 0]
    losses = profits[profits < 0]

    total_trades = len(profits)

    # =========================
    # WINRATE
    # =========================
    winrate = (len(wins) / total_trades) * 100

    # =========================
    # PROFIT FACTOR
    # =========================
    if len(losses) > 0:
        profit_factor = abs(wins.sum() / losses.sum())
    else:
        profit_factor = float("inf")

    # =========================
    # BALANCE CURVE
    # =========================
    equity = initial_capital + np.cumsum(profits)

    peak = np.maximum.accumulate(equity)

    drawdown = equity - peak

    max_dd = drawdown.min()

    # =========================
    # BASIC STATS
    # =========================
    net_profit = profits.sum()
    final_balance = initial_capital + net_profit

    avg_win = wins.mean() if len(wins) > 0 else 0
    avg_loss = losses.mean() if len(losses) > 0 else 0

    rr_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0

    # =========================
    # EXPECTANCY
    # =========================
    expectancy = (winrate/100 * avg_win) + ((1 - winrate/100) * avg_loss)

    return {
        "total_trades": total_trades,
        "winrate": round(winrate, 2),
        "profit_factor": round(profit_factor, 2),
        "max_drawdown": round(float(max_dd), 2),
        "net_profit": round(float(net_profit), 2),
        "initial_capital": round(float(initial_capital), 2),
        "final_balance": round(float(final_balance), 2),
        "avg_win": round(float(avg_win), 3),
        "avg_loss": round(float(avg_loss), 3),
        "rr_ratio": round(float(rr_ratio), 2),
        "expectancy": round(float(expectancy), 3)
    }