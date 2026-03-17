import numpy as np


class SignalModel:

    def score(self, features):

        score = 0

        if features["ema_distance"] > 0.5:
            score += 1

        if features["atr_ratio"] > 1:
            score += 1

        if features["body_ratio"] > 0.4:
            score += 1

        if features["volume_ratio"] > 1.2:
            score += 1

        probability = score / 4

        return probability