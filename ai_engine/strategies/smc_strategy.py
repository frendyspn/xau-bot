import pandas as pd
import numpy as np

class SMCStrategy:
    def __init__(self):
        self.points = {"HH": 0.0, "HL": 0.0, "LH": 0.0, "LL": 0.0}
        
    def generate_signal(self, df):
        if len(df) < 50:
            return None, "Wait", 0, "NONE", "NONE", {}

        highs = df['high']
        lows = df['low']
        closes = df['close']
        
        # Lookback diperlebar sedikit agar struktur lebih stabil
        last_hh = highs.tail(20).max()
        last_ll = lows.tail(20).min()
        
        # Equilibrium (Harga Tengah)
        range_max = highs.tail(40).max()
        range_min = lows.tail(40).min()
        equilibrium = (range_max + range_min) / 2
        
        # 1. DETEKSI FVG (Momentum Hunter)
        fvg_type = "NONE"
        fvg_data = {"top": 0, "bottom": 0}
        
        c1_high, c1_low = highs.iloc[-3], lows.iloc[-3]
        c3_high, c3_low = highs.iloc[-1], lows.iloc[-1]
        
        if c1_low > c3_high: 
            fvg_type = "BEARISH"
            fvg_data = {"top": float(c1_low), "bottom": float(c3_high)}
        elif c3_low > c1_high: 
            fvg_type = "BULLISH"
            fvg_data = {"top": float(c3_low), "bottom": float(c1_high)}

        # 2. LOGIKA EKSEKUSI HYBRID
        curr_close = closes.iloc[-1]
        sig = None
        reason = "Scanning"
        struct = "NONE"
        
        # BUY LOGIC
        if curr_close > last_hh:
            # Entry jika ada Momentum (FVG) ATAU Harga sedang Diskon
            if fvg_type == "BULLISH":
                sig = "BUY"
                reason = "BOS UP + FVG Momentum"
                struct = "BOS"
            elif curr_close < (equilibrium + (equilibrium * 0.005)):
                sig = "BUY"
                reason = "BOS UP + Discount Zone"
                struct = "BOS"
            else:
                reason = "BOS UP (No Momentum & Too Expensive)"

        # SELL LOGIC
        elif curr_close < last_ll:
            if fvg_type == "BEARISH":
                sig = "SELL"
                reason = "BOS DOWN + FVG Momentum"
                struct = "BOS"
            elif curr_close > (equilibrium - (equilibrium * 0.005)):
                sig = "SELL"
                reason = "BOS DOWN + Premium Zone"
                struct = "BOS"
            else:
                reason = "BOS DOWN (No Momentum & Too Cheap)"

        # 3. RESET POINTS (0 jika tidak ada penembusan)
        self.points = {"HH": 0.0, "HL": 0.0, "LH": 0.0, "LL": 0.0}
        if curr_close > last_hh: self.points["HH"] = float(curr_close)
        elif curr_close < last_ll: self.points["LL"] = float(curr_close)

        smc_data = {
            "reasoning": reason,
            "fvg": fvg_data,
            "points": self.points,
            "equilibrium": equilibrium
        }

        # OB Val sebagai referensi SL
        ob_val = lows.tail(10).min() if sig == "BUY" else highs.tail(10).max()
        
        return sig, reason, ob_val, struct, fvg_type, smc_data