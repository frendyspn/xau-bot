import MetaTrader5 as mt5
import pandas as pd
import pandas_ta as ta

class DataFetcher:
    def __init__(self, symbol="XAUUSD", timeframe=mt5.TIMEFRAME_M15):
        self.symbol = symbol
        self.timeframe = timeframe

    def get_raw_data(self, n=500):
        """Mengambil data mentah dari MT5"""
        # Kita ambil 500 baris agar indikator EMA 200 dan BB benar-benar stabil
        rates = mt5.copy_rates_from_pos(self.symbol, self.timeframe, 0, n)
        if rates is None or len(rates) == 0:
            print(f"❌ Gagal ambil data mentah untuk {self.symbol}")
            return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df

    def get_processed_data(self):
        # 1. Ambil data mentah
        df = self.get_raw_data(500) 
        if df.empty: return df

        # 2. Indikator untuk TREND FOLLOWING (Sesi London/NY)
        df.ta.ema(length=50, append=True)
        df.ta.ema(length=200, append=True)
        df.ta.macd(append=True)
        df.ta.adx(append=True)

        # 3. Indikator untuk ASIA SCALPER (Sesi Asia Jam 09:00)
        # Bollinger Bands (20, 2)
        df.ta.bbands(length=20, std=2, append=True)
        # RSI (14)
        df.ta.rsi(length=14, append=True)

        df.ta.stoch(high='high', low='low', k=5, d=3, append=True)
        
        # 4. Cleanup
        # Menghapus baris awal yang NaN agar tidak menyebabkan error saat perhitungan di strategi
        df.dropna(inplace=True)
        
        return df

    def get_multi_tf_data(self, symbol, count=100):
        # Ambil data M15 untuk eksekusi
        rates_m15 = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M15, 0, count)
        df_m15 = pd.DataFrame(rates_m15)
        df_m15['time'] = pd.to_datetime(df_m15['time'], unit='s')

        # Ambil data H1 untuk arah trend besar (Bias)
        rates_h1 = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, count)
        df_h1 = pd.DataFrame(rates_h1)
        df_h1['time'] = pd.to_datetime(df_h1['time'], unit='s')
        
        return df_m15, df_h1