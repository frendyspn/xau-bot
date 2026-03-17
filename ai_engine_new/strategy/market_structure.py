import pandas as pd


class MarketStructure:

    def detect_bos(self, df, i, lookback=20):

        if i < lookback:
            return None

        window = df.iloc[i-lookback:i]

        high = window["high"].max()
        low = window["low"].min()

        curr = df.iloc[i]

        if curr["close"] > high:
            return "BOS_UP"

        if curr["close"] < low:
            return "BOS_DOWN"

        return None


    def trend_bias(self, df, i):

        ema = df.iloc[i]["ema200"]
        price = df.iloc[i]["close"]

        if price > ema:
            return "UP"

        if price < ema:
            return "DOWN"

        return None