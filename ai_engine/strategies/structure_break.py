import pandas as pd

class StructureBreakStrategy:
    def __init__(self, window=5):
        self.window = window

    def generate_signal(self, df):
        if len(df) < 30: return None, "Data Kurang", 0, 0
        
        # 1. Deteksi High/Low (Sama seperti logika loe tadi)
        df['sh'] = df['high'].rolling(window=self.window*2+1, center=True).max()
        df['sl'] = df['low'].rolling(window=self.window*2+1, center=True).min()
        
        # Ambil titik pivot terakhir
        valid_highs = df['sh'].dropna().tail(2)
        valid_lows = df['sl'].dropna().tail(2)
        
        if len(valid_highs) < 2 or len(valid_lows) < 2:
            return None, "Scanning Structure", 0, 0

        h1 = valid_highs.iloc[-2] # High sebelumnya (Atap)
        l1 = valid_lows.iloc[-2]  # Low sebelumnya (Lantai)
        
        # HL/LH untuk SL
        last_hl = valid_lows.iloc[-1]
        last_lh = valid_highs.iloc[-1]
        
        curr_price = df['close'].iloc[-1]
        
        # 2. Eksekusi BOS (Break of Structure)
        if curr_price > h1:
            # BOS UP -> BUY. SL di HL terakhir
            reason = f"BOS UP Detected! SL at HL: {last_hl:.2f}"
            return "BUY", reason, last_hl, (curr_price + (curr_price - last_hl) * 2)
            
        elif curr_price < l1:
            # BOS DOWN -> SELL. SL di LH terakhir
            reason = f"BOS DOWN Detected! SL at LH: {last_lh:.2f}"
            return "SELL", reason, last_lh, (curr_price - (last_lh - curr_price) * 2)

        return None, "Wait for Breakout", 0, 0