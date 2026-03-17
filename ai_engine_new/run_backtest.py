import MetaTrader5 as mt5

from data_loader_mt5 import MT5DataLoader
from strategy.smc_strategy import SMCStrategy
from strategy.support_resistance import SupportResistanceBalancedPlusStrategy, SupportResistanceBalancedStrategy, SupportResistanceMediumStrategy, SupportResistanceStrategy
from backtest_engine import BacktestEngine
from analytics.performance_metrics import calculate_metrics
from time_utils import format_datetime_utc_plus_7


def format_optional_metric(value):
	return "N/A" if value is None else value


def print_backtest_summary(stats, period_start, period_end):
	print("\n=== Ringkasan Backtest ===")
	print(
		f"Periode Data   : {format_datetime_utc_plus_7(period_start)} s/d {format_datetime_utc_plus_7(period_end)}"
	)
	print(f"Jumlah Hari    : {stats['period_days']}")
	print(f"Hari Ada Trade : {stats['active_days']}")
	print(f"Total Trades   : {stats['total_trades']}")
	print(f"Trade/Hari     : {stats['trades_per_day']}")
	print(f"Trade/Hari Aktif: {stats['trades_per_active_day']}")
	print(f"Win Rate       : {stats['winrate']}%")
	print(f"Profit Factor  : {stats['profit_factor']}")
	print(f"Max Drawdown   : {stats['max_drawdown']}")
	print(f"Net Profit     : {stats['net_profit']}")
	print(f"Initial Modal  : {format_optional_metric(stats['initial_capital'])}")
	print(f"Final Balance  : {format_optional_metric(stats['final_balance'])}")
	print(f"Avg Win        : {stats['avg_win']}")
	print(f"Avg Loss       : {stats['avg_loss']}")
	print(f"RR Ratio       : {stats['rr_ratio']}")
	print(f"Expectancy     : {stats['expectancy']}")


def print_strategy_header(strategy_name):
	print(f"\n{'=' * 10} {strategy_name} {'=' * 10}")


def print_trade_log(trades, initial_capital=None):
	print("=== Log Posisi Trading ===")

	if not trades:
		print("Tidak ada posisi yang terbuka.")
		return

	running_balance = 0.0 if initial_capital is None else float(initial_capital)

	for index, trade in enumerate(trades, start=1):
		running_balance += float(trade["profit"])
		print(
			f"#{index} {trade['signal']} {trade['status']} | "
			f"open={format_datetime_utc_plus_7(trade['entry_time'])} @ {trade['entry_price']:.2f} | "
			f"sl={trade['sl']:.2f} | tp={trade['tp']:.2f} | "
			f"close={format_datetime_utc_plus_7(trade['exit_time'])} @ {trade['exit_price']:.2f} | "
			f"profit={trade['profit']:.2f} | saldo={running_balance:.2f}"
		)


def run_strategy_backtest(strategy_name, strategy, df, point, period_start, period_end, initial_capital=None, log_trades=False):
	print_strategy_header(strategy_name)
	engine = BacktestEngine(strategy, point)
	trades = engine.run(df, log_trades=log_trades)
	stats = calculate_metrics(
		trades,
		period_start=period_start,
		period_end=period_end,
		initial_capital=initial_capital,
	)
	print_trade_log(trades, initial_capital=initial_capital)
	print_backtest_summary(stats, period_start, period_end)
	return stats


SYMBOL = "XAUUSDu"
INITIAL_CAPITAL = 10

loader = MT5DataLoader(SYMBOL)

loader.connect()

df = loader.get_data(mt5.TIMEFRAME_M1, 3000)

period_start = df.iloc[0]["time"]
period_end = df.iloc[-1]["time"]

point = mt5.symbol_info(SYMBOL).point

# run_strategy_backtest(
# 	strategy_name="SMC Strategy",
# 	strategy=SMCStrategy(),
# 	df=df,
# 	point=point,
# 	period_start=period_start,
# 	period_end=period_end,
# 	log_trades=True,
# )

run_strategy_backtest(
	strategy_name="Support Resistance Strategy (Balanced+)",
	strategy=SupportResistanceBalancedPlusStrategy(),
	df=df,
	point=point,
	period_start=period_start,
	period_end=period_end,
	initial_capital=INITIAL_CAPITAL,
	log_trades=True,
)

loader.shutdown()