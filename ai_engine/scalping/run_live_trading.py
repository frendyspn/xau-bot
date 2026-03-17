import MetaTrader5 as mt5
import pandas as pd
import time

from strategy_liquidity_ob import LiquidityOrderBlockStrategy

SYMBOL = "XAUUSD"
LOT = 0.01

mt5.initialize()

strategy = LiquidityOrderBlockStrategy()

print("BOT STARTED...")

while True:

    rates = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_M1, 0, 500)

    df = pd.DataFrame(rates)

    df["time"] = pd.to_datetime(df["time"], unit="s")

    df = strategy.add_indicators(df)

    i = len(df) - 1

    signal = strategy.generate_signal(df, i)

    if signal:

        price = mt5.symbol_info_tick(SYMBOL).ask if signal=="BUY" else mt5.symbol_info_tick(SYMBOL).bid

        point = mt5.symbol_info(SYMBOL).point

        sl = price - 250*point if signal=="BUY" else price + 250*point
        tp = price + 450*point if signal=="BUY" else price - 450*point

        order = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": SYMBOL,
            "volume": LOT,
            "type": mt5.ORDER_TYPE_BUY if signal=="BUY" else mt5.ORDER_TYPE_SELL,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": 20,
            "magic": 123456,
            "comment": "AI_SCALPER",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(order)

        print("TRADE:", signal, result)

    else:
        print("NO SIGNAL -", df.iloc[i]["time"])

    time.sleep(60)