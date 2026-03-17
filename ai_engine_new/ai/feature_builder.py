import pandas as pd


class FeatureBuilder:

    def build(self, df, i):

        curr = df.iloc[i]

        atr = curr["atr"]

        features = {
            "ema_distance": abs(curr["close"] - curr["ema200"]) / atr,
            "atr_ratio": curr["atr"] / curr["atr_mean"],
            "body_ratio": abs(curr["close"] - curr["open"]) / (curr["high"] - curr["low"]),
            "volume_ratio": curr["volume"] / df["volume"].rolling(50).mean().iloc[i],
        }

        return features