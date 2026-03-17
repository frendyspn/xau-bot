import numpy as np


def calculate_metrics(trades, period_start=None, period_end=None, initial_capital=None):
	base_capital = 0.0 if initial_capital is None else float(initial_capital)
	period_days = 0
	active_days = 0
	trades_per_day = 0.0
	trades_per_active_day = 0.0

	if period_start is not None and period_end is not None:
		period_days = max((period_end.date() - period_start.date()).days + 1, 1)

	if trades:
		active_days = len({trade["entry_time"].date() for trade in trades if trade.get("entry_time") is not None})

	if period_days > 0:
		trades_per_day = len(trades) / period_days

	if active_days > 0:
		trades_per_active_day = len(trades) / active_days

	if not trades:
		return {
			"total_trades": 0,
			"winrate": 0,
			"profit_factor": 0,
			"max_drawdown": 0,
			"net_profit": 0,
			"initial_capital": None if initial_capital is None else round(base_capital, 2),
			"final_balance": None if initial_capital is None else round(base_capital, 2),
			"avg_win": 0,
			"avg_loss": 0,
			"rr_ratio": 0,
			"expectancy": 0,
			"period_days": period_days,
			"active_days": active_days,
			"trades_per_day": round(float(trades_per_day), 3),
			"trades_per_active_day": round(float(trades_per_active_day), 3),
		}

	profits = np.array([t["profit"] for t in trades])

	wins = profits[profits > 0]
	losses = profits[profits < 0]
	total_trades = len(profits)

	winrate = (len(wins) / total_trades) * 100

	if len(losses) > 0:
		profit_factor = float(abs(wins.sum() / losses.sum()))
	else:
		profit_factor = float("inf")

	equity = base_capital + np.cumsum(profits)
	peak = np.maximum.accumulate(equity)
	drawdown = equity - peak
	max_dd = drawdown.min()

	net_profit = profits.sum()
	final_balance = base_capital + net_profit

	avg_win = wins.mean() if len(wins) > 0 else 0
	avg_loss = losses.mean() if len(losses) > 0 else 0
	rr_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0

	expectancy = (winrate / 100 * avg_win) + ((1 - winrate / 100) * avg_loss)

	return {
		"total_trades": total_trades,
		"winrate": round(float(winrate), 2),
		"profit_factor": round(float(profit_factor), 2),
		"max_drawdown": round(float(max_dd), 2),
		"net_profit": round(float(net_profit), 2),
		"initial_capital": None if initial_capital is None else round(base_capital, 2),
		"final_balance": None if initial_capital is None else round(float(final_balance), 2),
		"avg_win": round(float(avg_win), 3),
		"avg_loss": round(float(avg_loss), 3),
		"rr_ratio": round(float(rr_ratio), 2),
		"expectancy": round(float(expectancy), 3),
		"period_days": period_days,
		"active_days": active_days,
		"trades_per_day": round(float(trades_per_day), 3),
		"trades_per_active_day": round(float(trades_per_active_day), 3),
	}
