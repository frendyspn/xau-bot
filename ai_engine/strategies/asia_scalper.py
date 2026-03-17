class AsiaScalperStrategy:
    def generate_signal(self, df):
        try:
            # Pastikan data cukup
            if len(df) < 20:
                return None, "Data belum cukup untuk BBands", None, None

            curr = df.iloc[-1]
            
            # Ambil nama kolom secara dinamis (Sistem cari string)
            bb_upper_cols = [c for c in df.columns if 'BBU' in c]
            bb_middle_cols = [c for c in df.columns if 'BBM' in c]
            bb_lower_cols = [c for c in df.columns if 'BBL' in c]
            rsi_cols = [c for c in df.columns if 'RSI' in c]
            
            # Cek apakah indikator sudah ada di dataframe
            if not all([bb_upper_cols, bb_middle_cols, bb_lower_cols, rsi_cols]):
                return None, "Indikator Asia belum siap", None, None

            close = float(curr['close'])
            rsi = float(curr[rsi_cols[0]])
            upper = float(curr[bb_upper_cols[0]])
            mid = float(curr[bb_middle_cols[0]])
            lower = float(curr[bb_lower_cols[0]])

            # LOGIKA BUY (Mean Reversion)
            if close <= lower and rsi < 30:
                # Target Profit di Middle Band, SL 200 pips ($2)
                tp_price = round(mid, 2)
                sl_price = round(close - 2.0, 2) 
                return "BUY", f"Asia Oversold (RSI:{rsi:.1f})", tp_price, sl_price
            
            # LOGIKA SELL (Mean Reversion)
            if close >= upper and rsi > 70:
                # Target Profit di Middle Band, SL 200 pips ($2)
                tp_price = round(mid, 2)
                sl_price = round(close + 2.0, 2)
                return "SELL", f"Asia Overbought (RSI:{rsi:.1f})", tp_price, sl_price
                
            return None, "Menunggu harga menyentuh Bollinger Band", None, None
            
        except Exception as e:
            print(f"❌ Error Asia Strategy: {e}")
            return None, f"Strategy Error", None, None