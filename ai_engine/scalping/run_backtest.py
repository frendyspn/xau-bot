import MetaTrader5 as mt5
import pandas as pd

from data_loader_mt5 import MT5DataLoader
from strategy_liquidity_ob import LiquidityOrderBlockStrategy
from backtest_engine import BacktestEngine
from performance_metrics import calculate_metrics


SYMBOL = "XAUUSDu"
TIMEFRAME = mt5.TIMEFRAME_M1
BARS = 10000
INITIAL_CAPITAL = 10.0


def main():

    print("\n===== START BACKTEST =====")

    loader = MT5DataLoader(SYMBOL)

    try:

        loader.connect()

        print("MT5 Connected")

        # =====================
        # LOAD DATA
        # =====================

        df = loader.get_data(TIMEFRAME, BARS)

        if df is None or df.empty:
            print("Data kosong dari MT5")
            return

        print(f"Symbol : {SYMBOL}")
        print(f"Candles : {len(df)}")
        print(f"From : {df['time'].iloc[0]}")
        print(f"To   : {df['time'].iloc[-1]}")

        # =====================
        # STRATEGY
        # =====================

        strategy = LiquidityOrderBlockStrategy()

        symbol_info = mt5.symbol_info(SYMBOL)

        if symbol_info is None:
            print("Symbol info tidak ditemukan")
            return

        point = symbol_info.point

        engine = BacktestEngine(strategy, point)

        # =====================
        # RUN BACKTEST
        # =====================

        trades = engine.run(df)

        # =====================
        # PERFORMANCE
        # =====================

        stats = calculate_metrics(trades, initial_capital=INITIAL_CAPITAL)

        print("\n===== BACKTEST RESULT =====")

        for k, v in stats.items():
            print(k, ":", v)

        # =====================
        # TRADE RECAP
        # =====================

        if trades:

            df_trades = pd.DataFrame(trades)

            df_trades["trade_no"] = range(1, len(df_trades) + 1)

            df_trades["running_profit"] = df_trades["profit"].cumsum().round(2)

            df_trades["running_balance"] = (
                INITIAL_CAPITAL + df_trades["running_profit"]
            ).round(2)

            display_cols = [
                "trade_no",
                "signal",
                "result",
                "entry_time",
                "exit_time",
                "entry_price",
                "exit_price",
                "sl_price",
                "tp_price",
                "bars_held",
                "profit",
                "running_balance",
            ]

            recap = df_trades[display_cols].copy()

            recap["entry_time"] = pd.to_datetime(
                recap["entry_time"]
            ).dt.strftime("%Y-%m-%d %H:%M")

            recap["exit_time"] = pd.to_datetime(
                recap["exit_time"]
            ).dt.strftime("%Y-%m-%d %H:%M")

            print("\n===== TRADE RECAP =====")

            with pd.option_context(
                "display.max_rows",
                None,
                "display.max_columns",
                None,
                "display.width",
                220,
            ):
                print(recap.to_string(index=False))

        else:
            print("\nTidak ada trade terbentuk")

    finally:
        loader.shutdown()
        print("\nMT5 Shutdown")


if __name__ == "__main__":
    main()