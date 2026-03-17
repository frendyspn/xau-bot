import MetaTrader5 as mt5
import pandas as pd

SYMBOL = "XAUUSD"

mt5.initialize()

mt5.symbol_select(SYMBOL, True)

rates = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_M1, 0, 1000)

print("Rates:", rates[:5])

mt5.shutdown()