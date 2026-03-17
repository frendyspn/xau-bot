import pandas as pd

class LiquiditySweepStrategy:

    def add_indicators(self, df):

        df = df.copy()

        df["ema200"] = df["close"].ewm(span=200).mean()

        return df


    def generate_signal(self, df, i):

        if i < 210:
            return None

        curr = df.iloc[i]

        lookback = df.iloc[i-10:i]

        high_liq = lookback["high"].max()
        low_liq = lookback["low"].min()

        if curr["close"] > curr["ema200"]:

            if curr["low"] < low_liq and curr["close"] > low_liq:
                return "BUY"

        if curr["close"] < curr["ema200"]:

            if curr["high"] > high_liq and curr["close"] < high_liq:
                return "SELL"

        return None