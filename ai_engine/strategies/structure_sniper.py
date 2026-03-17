import pandas as pd

class StructureSniperStrategy:
    def __init__(self, window=5):
        self.window = window

    def generate_signal(self, df):
        if len(df) < 50: 
            return None, "Data Kurang", 0, 0
        
        # 1. Deteksi High/Low untuk Struktur
        df['sh'] = df['high'].rolling(window=self.window*2+1, center=True).max()
        df['sl'] = df['low'].rolling(window=self.window*2+1, center=True).min()
        
        valid_highs = df['sh'].dropna().tail(2)
        valid_lows = df['sl'].dropna().tail(2)
        
        if len(valid_highs) < 2 or len(valid_lows) < 2:
            return None, "Scanning Structure", 0, 0

        h1 = valid_highs.iloc[-2] # High sebelumnya (Atap BOS)
        l1 = valid_lows.iloc[-2]  # Low sebelumnya (Lantai BOS)
        
        # Titik SL Struktural
        last_hl = valid_lows.iloc[-1]
        last_lh = valid_highs.iloc[-1]
        
        curr_price = df['close'].iloc[-1]
        
        # 2. Logika BOS (Break of Structure)
        # Entry BUY jika tembus High sebelumnya
        if curr_price > h1:
            risk = curr_price - last_hl
            if risk <= 0: return None, "Risk Invalid", 0, 0
            tp = curr_price + (risk * 2) # Target RR 1:2
            reason = f"BOS UP! Entry at {curr_price:.2f}"
            return "BUY", reason, last_hl, tp
            
        # Entry SELL jika tembus Low sebelumnya
        elif curr_price < l1:
            risk = last_lh - curr_price
            if risk <= 0: return None, "Risk Invalid", 0, 0
            tp = curr_price - (risk * 2) # Target RR 1:2
            reason = f"BOS DOWN! Entry at {curr_price:.2f}"
            return "SELL", reason, last_lh, tp

        return None, "Wait for Breakout", 0, 0