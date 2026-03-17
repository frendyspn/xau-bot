import pandas as pd
import numpy as np


class LiquidityOrderBlockStrategy:

    def add_indicators(self, df):

        df = df.copy()

        df["ema200"] = df["close"].ewm(span=200).mean()

        df["atr"] = (df["high"] - df["low"]).rolling(14).mean()

        return df


    def generate_signal(self, df, i):

        if i < 220:
            return None

        curr = df.iloc[i]
        prev = df.iloc[i-1]

        # ========================
        # Fair Value Gap detection
        # ========================

        c1 = df.iloc[i-2]
        c2 = df.iloc[i-1]
        c3 = df.iloc[i]

        bull_fvg = c1["high"] < c3["low"]
        bear_fvg = c1["low"] > c3["high"]

        # ATR volatility filter
        atr_mean = df["atr"].rolling(100).mean().iloc[i]

        if curr["atr"] < atr_mean:
            return None

        # distance from EMA filter
        distance = abs(curr["close"] - curr["ema200"])

        if distance < curr["atr"] * 0.5:
            return None

        # session filter
        hour = curr["time"].hour

        # killzone trading hours
        if not (13 <= hour <= 17 or 19 <= hour <= 22):
            return None

        # trend
        trend = None

        if curr["close"] > curr["ema200"]:
            trend = "UP"

        if curr["close"] < curr["ema200"]:
            trend = "DOWN"

        lookback = df.iloc[i-15:i]

        high_liq = lookback["high"].max()
        low_liq = lookback["low"].min()

        atr = curr["atr"]

        # =================
        # BUY SETUP
        # =================

        if trend == "UP" and bull_fvg:

            sweep = low_liq - curr["low"]

            if sweep > atr * 0.9:

                if curr["close"] > low_liq:

                    body = abs(curr["close"] - curr["open"])
                    range_c = curr["high"] - curr["low"]

                    if body > range_c * 0.5:

                        return "BUY"

        # =================
        # SELL SETUP
        # =================

        if trend == "DOWN" and bear_fvg:

            sweep = curr["high"] - high_liq

            if sweep > atr * 0.5:

                if curr["close"] < high_liq:

                    body = abs(curr["close"] - curr["open"])
                    range_c = curr["high"] - curr["low"]

                    if body > range_c * 0.7:

                        return "SELL"

        return None