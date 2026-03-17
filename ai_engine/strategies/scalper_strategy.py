import pandas as pd
import numpy as np
from datetime import time

class ExtremePullbackScalper:

    def generate_signal(self, df_m1, df_m5):

        if len(df_m1) < 50 or len(df_m5) < 200:
            return None, "Not enough data", {}

        # =========================
        # 1. SESSION FILTER
        # =========================
        curr_time = df_m1.iloc[-1]['time'].time()

        if not (
            time(14,0) <= curr_time <= time(18,0) or
            time(19,0) <= curr_time <= time(23,0)
        ):
            return None, "Outside Session", {}

        # =========================
        # 2. TREND FILTER M5
        # =========================
        df_m5 = df_m5.copy()

        df_m5["ema200"] = df_m5["close"].ewm(span=200).mean()

        m5 = df_m5.iloc[-1]

        trend = None

        if m5["close"] > m5["ema200"]:
            trend = "UP"
        elif m5["close"] < m5["ema200"]:
            trend = "DOWN"
        else:
            return None, "Flat", {}

        # =========================
        # 3. INDICATORS M1
        # =========================
        df_m1 = df_m1.copy()

        # Bollinger
        df_m1["ma20"] = df_m1["close"].rolling(20).mean()
        df_m1["std"] = df_m1["close"].rolling(20).std()

        df_m1["bb_upper"] = df_m1["ma20"] + 2 * df_m1["std"]
        df_m1["bb_lower"] = df_m1["ma20"] - 2 * df_m1["std"]

        # RSI
        delta = df_m1["close"].diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()

        rs = avg_gain / (avg_loss + 1e-9)

        df_m1["rsi"] = 100 - (100/(1+rs))

        curr = df_m1.iloc[-1]
        prev = df_m1.iloc[-2]

        signal = None

        # =========================
        # 4. BUY SETUP
        # =========================
        if trend == "UP":

            if (
                curr["low"] <= curr["bb_lower"] and
                curr["rsi"] < 30 and
                prev["close"] < prev["open"] and
                curr["close"] > curr["open"]
            ):
                signal = "BUY"

        # =========================
        # 5. SELL SETUP
        # =========================
        if trend == "DOWN":

            if (
                curr["high"] >= curr["bb_upper"] and
                curr["rsi"] > 70 and
                prev["close"] > prev["open"] and
                curr["close"] < curr["open"]
            ):
                signal = "SELL"

        return signal, trend, {
            "rsi": curr["rsi"],
            "bb_upper": curr["bb_upper"],
            "bb_lower": curr["bb_lower"]
        }