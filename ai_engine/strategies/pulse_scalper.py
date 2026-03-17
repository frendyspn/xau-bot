import pandas_ta as ta

class PulseScalperStrategy:
    def generate_signal(self, df):
        try:
            if len(df) < 20: return None, "Data kurang", None, None
            
            curr = df.iloc[-1]
            prev = df.iloc[-2]
            
            # Ambil kolom Stochastic (K dan D)
            stoch_k_col = [c for c in df.columns if 'STOCHk' in c][0]
            stoch_d_col = [c for c in df.columns if 'STOCHd' in c][0]
            
            k = curr[stoch_k_col]
            d = curr[stoch_d_col]
            prev_k = prev[stoch_k_col]
            prev_d = prev[stoch_d_col]
            
            # LOGIKA BUY: Golden Cross di area Oversold (<20)
            if prev_k < prev_d and k > d and k < 20:
                tp_price = round(curr['close'] + 1.2, 2) # Target $1.2
                sl_price = round(curr['close'] - 1.0, 2) # Resiko $1.0
                return "BUY", f"Pulse Bullish (K:{k:.1f})", tp_price, sl_price
                
            # LOGIKA SELL: Death Cross di area Overbought (>80)
            if prev_k > prev_d and k < d and k > 80:
                tp_price = round(curr['close'] - 1.2, 2)
                sl_price = round(curr['close'] + 1.0, 2)
                return "SELL", f"Pulse Bearish (K:{k:.1f})", tp_price, sl_price
                
            return None, "Wait Momentum", None, None
        except Exception as e:
            return None, f"Pulse Error: {e}", None, None