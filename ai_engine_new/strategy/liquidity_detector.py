import pandas as pd
import numpy as np


class LiquidityDetector:

    def __init__(self, tolerance=0.0003, lookback=30):
        """
        tolerance : jarak maksimum antar high/low untuk dianggap equal
        lookback  : jumlah candle untuk scan liquidity
        """

        self.tolerance = tolerance
        self.lookback = lookback


    # =====================================
    # EQUAL HIGHS
    # =====================================

    def detect_equal_highs(self, df, i):

        start = max(0, i - self.lookback)
        window = df.iloc[start:i]

        highs = window["high"].values

        levels = []

        for j in range(len(highs)):

            for k in range(j + 1, len(highs)):

                if abs(highs[j] - highs[k]) < self.tolerance:
                    levels.append((highs[j] + highs[k]) / 2)

        if levels:
            return np.mean(levels)

        return None


    # =====================================
    # EQUAL LOWS
    # =====================================

    def detect_equal_lows(self, df, i):

        start = max(0, i - self.lookback)
        window = df.iloc[start:i]

        lows = window["low"].values

        levels = []

        for j in range(len(lows)):

            for k in range(j + 1, len(lows)):

                if abs(lows[j] - lows[k]) < self.tolerance:
                    levels.append((lows[j] + lows[k]) / 2)

        if levels:
            return np.mean(levels)

        return None


    # =====================================
    # LIQUIDITY SWEEP DETECTION
    # =====================================

    def detect_sweep(self, df, i):

        curr = df.iloc[i]

        eq_high = self.detect_equal_highs(df, i)
        eq_low = self.detect_equal_lows(df, i)

        sweep_up = False
        sweep_down = False

        if eq_high is not None:
            if curr["high"] > eq_high and curr["close"] < eq_high:
                sweep_up = True

        if eq_low is not None:
            if curr["low"] < eq_low and curr["close"] > eq_low:
                sweep_down = True

        return sweep_up, sweep_down


    # =====================================
    # SWING DETECTION
    # =====================================

    def detect_swing_high(self, df, i):

        if i < 3 or i >= len(df) - 3:
            return False

        curr = df.iloc[i]["high"]

        left = df.iloc[i-3:i]["high"].max()
        right = df.iloc[i+1:i+4]["high"].max()

        return curr > left and curr > right


    def detect_swing_low(self, df, i):

        if i < 3 or i >= len(df) - 3:
            return False

        curr = df.iloc[i]["low"]

        left = df.iloc[i-3:i]["low"].min()
        right = df.iloc[i+1:i+4]["low"].min()

        return curr < left and curr < right


    # =====================================
    # LIQUIDITY PRESSURE SCORE
    # =====================================

    def liquidity_score(self, df, i):

        score = 0

        sweep_up, sweep_down = self.detect_sweep(df, i)

        if sweep_up:
            score += 1

        if sweep_down:
            score += 1

        if self.detect_swing_high(df, i):
            score += 1

        if self.detect_swing_low(df, i):
            score += 1

        return score