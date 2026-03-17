import pandas as pd
import numpy as np


class LiquidityOrderBlockStrategy:

    def add_indicators(self, df):

        df = df.copy()

        # EMA
        df["ema200"] = df["close"].ewm(span=200).mean()

        # TRUE ATR
        high_low = df["high"] - df["low"]
        high_close = abs(df["high"] - df["close"].shift())
        low_close = abs(df["low"] - df["close"].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)

        df["atr"] = tr.rolling(14).mean()

        df["atr_mean"] = df["atr"].rolling(100).mean()

        return df


    def generate_signal(self, df, i):

        if i < 220:
            return None

        curr = df.iloc[i]

        atr = curr["atr"]

        if pd.isna(atr):
            return None

        # ========================
        # FVG DETECTION
        # ========================

        c1 = df.iloc[i-2]
        c3 = df.iloc[i]

        bull_fvg = (
            c1["high"] < c3["low"]
            and (c3["low"] - c1["high"]) > atr * 0.1
        )

        bear_fvg = (
            c1["low"] > c3["high"]
            and (c1["low"] - c3["high"]) > atr * 0.1
        )

        # ========================
        # VOLATILITY FILTER
        # ========================

        if curr["atr"] < curr["atr_mean"] * 0.8:
            return None

        # ========================
        # TREND FILTER
        # ========================

        if curr["close"] > curr["ema200"]:
            trend = "UP"
        elif curr["close"] < curr["ema200"]:
            trend = "DOWN"
        else:
            return None

        # ========================
        # EMA DISTANCE FILTER
        # ========================

        distance = abs(curr["close"] - curr["ema200"])

        if distance < atr * 0.2:
            return None

        # ========================
        # SESSION FILTER
        # ========================

        hour = curr["time"].hour

        if not (13 <= hour <= 17 or 19 <= hour <= 22):
            return None

        # ========================
        # LIQUIDITY ZONE
        # ========================

        lookback = df.iloc[i-15:i]

        high_liq = lookback["high"].max()
        low_liq = lookback["low"].min()

        # ========================
        # BUY SETUP
        # ========================

        if trend == "UP" and bull_fvg:

            sweep = low_liq - curr["low"]

            if sweep > atr * 0.3:

                if curr["close"] > low_liq:

                    body = abs(curr["close"] - curr["open"])
                    range_c = curr["high"] - curr["low"]

                    if body > range_c * 0.3:

                        return "BUY"

        # ========================
        # SELL SETUP
        # ========================

        if trend == "DOWN" and bear_fvg:

            sweep = curr["high"] - high_liq

            if sweep > atr * 0.3:

                if curr["close"] < high_liq:

                    body = abs(curr["close"] - curr["open"])
                    range_c = curr["high"] - curr["low"]

                    if body > range_c * 0.3:

                        return "SELL"

        return None