from time_utils import format_datetime_utc_plus_7


class BacktestEngine:

    def __init__(self, strategy, point):

        self.strategy = strategy
        self.point = point


    def run(self, df, log_trades=False):

        df = self.strategy.add_indicators(df)

        trades = []

        SL = 250 * self.point
        TP = 450 * self.point

        for i in range(200, len(df)-60):

            signal = self.strategy.generate_signal(df, i)

            if signal is None:
                continue

            entry = df.iloc[i]["close"]
            entry_time = df.iloc[i]["time"]

            if signal == "BUY":

                sl = entry - SL
                tp = entry + TP

            else:

                sl = entry + SL
                tp = entry - TP

            if log_trades:
                print(
                    f"[OPEN] {signal} | time={format_datetime_utc_plus_7(entry_time)} | entry={entry:.2f} | sl={sl:.2f} | tp={tp:.2f}"
                )

            for j in range(i+1, i+60):

                high = df.iloc[j]["high"]
                low = df.iloc[j]["low"]
                exit_time = df.iloc[j]["time"]

                if signal == "BUY":

                    if low <= sl:
                        trade = {
                            "signal": signal,
                            "entry_time": entry_time,
                            "entry_price": float(entry),
                            "sl": float(sl),
                            "tp": float(tp),
                            "exit_time": exit_time,
                            "exit_price": float(sl),
                            "status": "LOSS",
                            "profit": -1.0,
                        }
                        trades.append(trade)
                        if log_trades:
                            print(
                                f"[CLOSE] {signal} LOSS | exit_time={format_datetime_utc_plus_7(exit_time)} | exit={sl:.2f} | profit=-1.00"
                            )
                        break

                    if high >= tp:
                        trade = {
                            "signal": signal,
                            "entry_time": entry_time,
                            "entry_price": float(entry),
                            "sl": float(sl),
                            "tp": float(tp),
                            "exit_time": exit_time,
                            "exit_price": float(tp),
                            "status": "WIN",
                            "profit": 1.8,
                        }
                        trades.append(trade)
                        if log_trades:
                            print(
                                f"[CLOSE] {signal} WIN  | exit_time={format_datetime_utc_plus_7(exit_time)} | exit={tp:.2f} | profit=1.80"
                            )
                        break

                else:

                    if high >= sl:
                        trade = {
                            "signal": signal,
                            "entry_time": entry_time,
                            "entry_price": float(entry),
                            "sl": float(sl),
                            "tp": float(tp),
                            "exit_time": exit_time,
                            "exit_price": float(sl),
                            "status": "LOSS",
                            "profit": -1.0,
                        }
                        trades.append(trade)
                        if log_trades:
                            print(
                                f"[CLOSE] {signal} LOSS | exit_time={format_datetime_utc_plus_7(exit_time)} | exit={sl:.2f} | profit=-1.00"
                            )
                        break

                    if low <= tp:
                        trade = {
                            "signal": signal,
                            "entry_time": entry_time,
                            "entry_price": float(entry),
                            "sl": float(sl),
                            "tp": float(tp),
                            "exit_time": exit_time,
                            "exit_price": float(tp),
                            "status": "WIN",
                            "profit": 1.8,
                        }
                        trades.append(trade)
                        if log_trades:
                            print(
                                f"[CLOSE] {signal} WIN  | exit_time={format_datetime_utc_plus_7(exit_time)} | exit={tp:.2f} | profit=1.80"
                            )
                        break

        return trades