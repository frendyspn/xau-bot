import pandas as pd
from strategy.liquidity_detector import LiquidityDetector
from strategy.market_structure import MarketStructure


class SMCStrategy:

    def __init__(self):

        self.liq = LiquidityDetector()
        self.structure = MarketStructure()


    def add_indicators(self, df):

        df = df.copy()

        df["ema200"] = df["close"].ewm(span=200).mean()

        high_low = df["high"] - df["low"]
        high_close = abs(df["high"] - df["close"].shift())
        low_close = abs(df["low"] - df["close"].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)

        df["atr"] = tr.rolling(14).mean()

        return df


    def generate_signal(self, df, i):

        if i < 200:
            return None

        trend = self.structure.trend_bias(df, i)

        sweep_up, sweep_down = self.liq.detect_sweep(df, i)

        bos = self.structure.detect_bos(df, i)

        curr = df.iloc[i]

        atr = curr["atr"]

        if atr is None:
            return None

        # session filter

        hour = curr["time"].hour

        if not (13 <= hour <= 17 or 19 <= hour <= 22):
            return None

        # BUY

        if trend == "UP" and sweep_down and bos == "BOS_UP":

            return "BUY"

        # SELL

        if trend == "DOWN" and sweep_up and bos == "BOS_DOWN":

            return "SELL"

        return None