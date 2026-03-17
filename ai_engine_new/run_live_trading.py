import MetaTrader5 as mt5
import time

from strategy.support_resistance import SupportResistanceBalancedPlusStrategy
from data_loader_mt5 import MT5DataLoader


SYMBOL = "XAUUSDu"
LOT = 0.01
MAGIC = 123456
TIMEFRAME = mt5.TIMEFRAME_M1
SL_POINTS = 250
TP_POINTS = 450
POLL_SECONDS = 5

loader = MT5DataLoader(SYMBOL)
loader.connect()

strategy = SupportResistanceBalancedPlusStrategy()
point = mt5.symbol_info(SYMBOL).point


def has_open_position():

    positions = mt5.positions_get(symbol=SYMBOL)

    if positions is None:
        return False

    for position in positions:
        if position.magic == MAGIC:
            return True

    return False


def send_order(signal, candle_time):

    tick = mt5.symbol_info_tick(SYMBOL)

    if tick is None:
        print("[ERROR] Gagal membaca tick harga terbaru.")
        return

    price = tick.ask

    if signal == "SELL":
        price = tick.bid

    sl_distance = SL_POINTS * point
    tp_distance = TP_POINTS * point

    if signal == "BUY":
        sl = price - sl_distance
        tp = price + tp_distance
    else:
        sl = price + sl_distance
        tp = price - tp_distance

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": SYMBOL,
        "volume": LOT,
        "type": mt5.ORDER_TYPE_BUY if signal == "BUY" else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": MAGIC,
        "comment": "SR BALANCED+ BOT",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    result = mt5.order_send(request)

    if result is None:
        print(f"[ERROR] Order {signal} gagal dikirim. candle={candle_time}")
        return

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(
            f"[REJECTED] {signal} | candle={candle_time} | retcode={result.retcode} | comment={result.comment}"
        )
        return

    print(
        f"[OPEN] {signal} | candle={candle_time} | price={price:.2f} | sl={sl:.2f} | tp={tp:.2f} | volume={LOT}"
    )


def run_live_trading():

    print("=== Live Trading Dimulai ===")
    print(f"Symbol         : {SYMBOL}")
    print("Timeframe      : M1")
    print(f"Lot            : {LOT}")
    print(f"SL Points      : {SL_POINTS}")
    print(f"TP Points      : {TP_POINTS}")

    last_candle_time = None

    while True:

        df = loader.get_data(TIMEFRAME, 300)

        df = strategy.add_indicators(df)

        signal_index = len(df) - 2

        if signal_index < 200:
            time.sleep(POLL_SECONDS)
            continue

        candle_time = df.iloc[signal_index]["time"]

        if candle_time == last_candle_time:
            time.sleep(POLL_SECONDS)
            continue

        last_candle_time = candle_time

        signal = strategy.generate_signal(df, signal_index)

        print(f"[SCAN] candle={candle_time} | signal={signal}")

        if signal is None:
            time.sleep(POLL_SECONDS)
            continue

        if has_open_position():
            print(f"[SKIP] Masih ada posisi aktif dari bot. candle={candle_time}")
            time.sleep(POLL_SECONDS)
            continue

        send_order(signal, candle_time)

        time.sleep(POLL_SECONDS)


try:
    run_live_trading()
except KeyboardInterrupt:
    print("\nLive trading dihentikan manual.")
finally:
    loader.shutdown()