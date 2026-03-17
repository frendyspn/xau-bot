import random


class ParameterOptimizer:

    def generate(self):

        params = {
            "fvg_size": random.uniform(0.05, 0.3),
            "sweep_size": random.uniform(0.2, 0.8),
            "body_ratio": random.uniform(0.3, 0.7),
        }

        return params