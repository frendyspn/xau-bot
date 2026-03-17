from backtest_engine import BacktestEngine
from performance_metrics import calculate_metrics


def optimize(df, strategy, point):

    results = []

    for sl in [200, 250, 300, 350]:
        for tp in [350, 400, 450, 500]:

            engine = BacktestEngine(strategy, point)

            engine.SL = sl * point
            engine.TP = tp * point

            trades = engine.run(df)

            stats = calculate_metrics(trades)

            results.append({
                "SL": sl,
                "TP": tp,
                "profit_factor": stats["profit_factor"],
                "winrate": stats["winrate"],
                "net_profit": stats["net_profit"]
            })

    results = sorted(results, key=lambda x: x["profit_factor"], reverse=True)

    return results[:10]