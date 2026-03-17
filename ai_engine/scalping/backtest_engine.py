import pandas as pd


class BacktestEngine:

    def __init__(self, strategy, point,
                 initial_capital=10.0,
                 risk_per_trade=0.02,
                 spread_points=30,
                 slippage_points=5):

        self.strategy = strategy
        self.point = point

        self.initial_capital = initial_capital
        self.equity = initial_capital

        self.risk_per_trade = risk_per_trade

        self.spread_points = spread_points
        self.slippage_points = slippage_points


    def run(self, df):

        df = self.strategy.add_indicators(df)

        trades = []

        cooldown = 20
        last_trade_index = -100

        equity = self.initial_capital

        for i in range(300, len(df) - 60):

            if i - last_trade_index < cooldown:
                continue

            signal = self.strategy.generate_signal(df, i)

            if signal is None:
                continue

            row = df.iloc[i]

            atr = row["atr"]

            if pd.isna(atr):
                continue

            # ==========================
            # DYNAMIC SL / TP
            # ==========================

            SL = atr * 1.2
            TP = atr * 2.0

            candle_range = row["high"] - row["low"]

            # ==========================
            # ORDER BLOCK ENTRY
            # ==========================

            if signal == "BUY":
                entry = row["low"] + candle_range * 0.3
            else:
                entry = row["high"] - candle_range * 0.3

            # ==========================
            # ENTRY CONFIRMATION
            # ==========================

            next_low = df.iloc[i+1]["low"]
            next_high = df.iloc[i+1]["high"]

            if signal == "BUY" and next_low > entry:
                continue

            if signal == "SELL" and next_high < entry:
                continue

            # ==========================
            # REAL SPREAD FROM DATA
            # ==========================

            spread = row["spread"] * self.point
            slippage = self.slippage_points * self.point

            if signal == "BUY":

                entry = entry + spread + slippage
                sl = entry - SL
                tp = entry + TP

            else:

                entry = entry - spread - slippage
                sl = entry + SL
                tp = entry - TP

            # ==========================
            # POSITION SIZE
            # ==========================

            risk_amount = equity * self.risk_per_trade

            lot_size = risk_amount / SL if SL > 0 else 0

            exit_price = None
            result = None

            for j in range(i + 1, i + 60):

                high = df.iloc[j]["high"]
                low = df.iloc[j]["low"]

                if signal == "BUY":

                    if low <= sl:
                        exit_price = sl
                        result = "SL"
                        break

                    if high >= tp:
                        exit_price = tp
                        result = "TP"
                        break

                else:

                    if high >= sl:
                        exit_price = sl
                        result = "SL"
                        break

                    if low <= tp:
                        exit_price = tp
                        result = "TP"
                        break

                if j == i + 59:
                    exit_price = df.iloc[j]["close"]
                    result = "TIME_EXIT"

            # ==========================
            # PROFIT CALCULATION
            # ==========================

            if signal == "BUY":
                pnl = (exit_price - entry) * lot_size
            else:
                pnl = (entry - exit_price) * lot_size

            equity += pnl

            trades.append({
                "signal": signal,
                "entry_time": row["time"],
                "exit_time": df.iloc[j]["time"],
                "entry_price": float(entry),
                "exit_price": float(exit_price),
                "sl_price": float(sl),
                "tp_price": float(tp),
                "result": result,
                "bars_held": j - i,
                "profit": float(pnl),
                "equity": float(equity)
            })

            last_trade_index = i

        return trades