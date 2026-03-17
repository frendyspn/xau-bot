import MetaTrader5 as mt5
import pandas as pd


class MT5DataLoader:

    def __init__(self, symbol):
        self.symbol = symbol


    def connect(self):

        if not mt5.initialize():
            raise RuntimeError("MT5 gagal connect")

        if not mt5.symbol_select(self.symbol, True):
            raise RuntimeError(f"Symbol tidak tersedia: {self.symbol}")


    def get_data(self, timeframe, bars=50000):

        # pastikan symbol aktif
        if not mt5.symbol_select(self.symbol, True):
            raise RuntimeError(f"Symbol tidak bisa dipilih: {self.symbol}")

        rates = mt5.copy_rates_from_pos(
            self.symbol,
            timeframe,
            0,
            bars
        )

        if rates is None:
            raise RuntimeError(f"MT5 error: {mt5.last_error()}")

        df = pd.DataFrame(rates)

        if df.empty:
            raise RuntimeError("Data kosong dari MT5")

        # =========================
        # FORMAT TIME
        # =========================
        df["time"] = pd.to_datetime(df["time"], unit="s")

        # =========================
        # SORT DATA
        # =========================
        df = df.sort_values("time").reset_index(drop=True)

        # =========================
        # VOLUME FIX
        # =========================
        if "tick_volume" in df.columns:
            df["volume"] = df["tick_volume"]
        else:
            df["volume"] = 0

        # =========================
        # SPREAD FIX
        # =========================
        if "spread" not in df.columns:
            df["spread"] = 0

        # =========================
        # BASIC CLEANING
        # =========================
        df = df.dropna()

        # pastikan numeric
        numeric_cols = [
            "open", "high", "low", "close",
            "volume", "spread"
        ]

        df[numeric_cols] = df[numeric_cols].astype(float)

        return df


    def shutdown(self):
        mt5.shutdown()