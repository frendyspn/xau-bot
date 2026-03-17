class TrendFollowingStrategy:
    def generate_signal(self, df):
        try:
            curr = df.iloc[-1]
            reason = "Menunggu Konfirmasi" # Default reason
            
            # 1. Cari kolom secara dinamis
            ema50_col = [c for c in df.columns if 'EMA' in c.upper() and '50' in c]
            ema200_col = [c for c in df.columns if 'EMA' in c.upper() and '200' in c]
            adx_col = [c for c in df.columns if 'ADX' in c]
            macd_col = [c for c in df.columns if 'MACD' in c and '_' in c and 'h' not in c.lower() and 's' not in c.lower()]
            
            if not all([ema50_col, ema200_col, adx_col, macd_col]):
                return None, "Indikator belum lengkap"

            # 2. Ambil Nilai
            ema50 = curr[ema50_col[0]]
            ema200 = curr[ema200_col[0]]
            adx = curr[adx_col[0]]
            macd = curr[macd_col[0]]
            close = curr['close']

            # 3. Logika Filter Kekuatan Tren (ADX)
            if adx < 25:
                return None, f"Market Sideways (ADX {adx:.1f} < 25)"

            # 4. Logika Eksekusi BUY
            if close > ema50 and ema50 > ema200:
                if macd > 0:
                    return "BUY", "Tren Naik Kuat & Momentum Positif"
                else:
                    return None, "Uptrend tapi MACD Momentum Negatif"
            
            # 5. Logika Eksekusi SELL
            elif close < ema50 and ema50 < ema200:
                if macd < 0:
                    return "SELL", "Tren Turun Kuat & Momentum Negatif"
                else:
                    return None, "Downtrend tapi MACD Momentum Positif"
                
            return None, "Harga berada di dalam area konsolidasi EMA"
            
        except Exception as e:
            return None, f"Error Strategy: {str(e)}"