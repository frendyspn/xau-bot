import MetaTrader5 as mt5
import pandas as pd


class MT5DataLoader:

    def __init__(self, symbol):

        self.symbol = symbol


    def connect(self):

        if not mt5.initialize():
            raise RuntimeError("MT5 connection failed")

        mt5.symbol_select(self.symbol, True)


    def get_data(self, timeframe, bars=50000):

        rates = mt5.copy_rates_from_pos(self.symbol, timeframe, 0, bars)

        df = pd.DataFrame(rates)

        df["time"] = pd.to_datetime(df["time"], unit="s")

        df["volume"] = df["tick_volume"]

        return df


    def shutdown(self):

        mt5.shutdown()