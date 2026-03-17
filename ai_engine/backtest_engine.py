import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime
from strategies.smc_strategy import SMCStrategy

def calculate_stochastic(df, period=5, smooth_k=3):
    """Menghitung Stochastic %K untuk filter kejenuhan harga"""
    low_min = df['low'].rolling(window=period).min()
    high_max = df['high'].rolling(window=period).max()
    stoch_k = 100 * (df['close'] - low_min) / (high_max - low_min)
    return stoch_k.rolling(window=smooth_k).mean()

def run_backtest_with_pnl(symbol="XAUUSD", days=14, lot=0.1):
    if not mt5.initialize():
        print("❌ Gagal inisialisasi MT5"); return

    print(f"📥 Menarik data historis {symbol}...")
    rates_m15 = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M15, 0, 100 * days * 4)
    rates_h1 = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, 24 * days)

    df_m15 = pd.DataFrame(rates_m15)
    df_h1 = pd.DataFrame(rates_h1)
    df_m15['time'] = pd.to_datetime(df_m15['time'], unit='s')
    df_h1['time'] = pd.to_datetime(df_h1['time'], unit='s')

    # Hitung Indikator Pendukung
    df_m15['stoch_k'] = calculate_stochastic(df_m15)
    
    strat = SMCStrategy()
    trades = []
    
    # KONFIGURASI TARGET
    tp_pips = 60  
    sl_pips = 30  
    cooldown_candles = 12 # Ditingkatkan jadi 3 jam supaya lebih selektif
    last_entry_idx = -cooldown_candles 

    print("🚀 Memulai Simulasi Sniper Final...")

    for i in range(100, len(df_m15) - 60):
        if i < (last_entry_idx + cooldown_candles): continue

        current_m15 = df_m15.iloc[i-100:i+1].copy()
        current_time = current_m15['time'].iloc[-1]
        entry_price = current_m15['close'].iloc[-1]
        k_val = current_m15['stoch_k'].iloc[-1]
        
        # 1. BIAS H1 (EMA 50)
        mask_h1 = df_h1[df_h1['time'] <= current_time]
        if len(mask_h1) < 50: continue
        h1_ema = mask_h1['close'].tail(50).ewm(span=50, adjust=False).mean().iloc[-1]
        h1_bias = "BULLISH" if mask_h1['close'].iloc[-1] > h1_ema else "BEARISH"

        # 2. CEK SINYAL SMC
        sig, reason, ob, struct, fvg_type, data = strat.generate_signal(current_m15)

        if sig:
            # --- THE FINAL FILTER ---
            is_aligned = (sig == "BUY" and h1_bias == "BULLISH") or (sig == "SELL" and h1_bias == "BEARISH")
            
            # Pulse Check: Buy hanya saat harga di bawah (K < 40), Sell saat di atas (K > 60)
            pulse_ok = (sig == "BUY" and k_val < 40) or (sig == "SELL" and k_val > 60)
            
            # Momentum Check: Wajib ada FVG atau harga menyentuh OB (Order Block)
            # Ini memastikan kita beli di 'area institusi'
            is_near_ob = abs(entry_price - ob) < 0.5 

            if is_aligned and pulse_ok and (fvg_type != "NONE" or is_near_ob):
                last_entry_idx = i 
                
                future_candles = df_m15.iloc[i+1 : i+60]
                outcome = "LOSS"
                profit = -sl_pips * lot * 1.0 
                
                sl_price = entry_price - (sl_pips * 0.1) if sig == "BUY" else entry_price + (sl_pips * 0.1)
                tp_price = entry_price + (tp_pips * 0.1) if sig == "BUY" else entry_price - (tp_pips * 0.1)

                for _, candle in future_candles.iterrows():
                    if sig == "BUY":
                        if candle['low'] <= sl_price: outcome = "LOSS"; break
                        elif candle['high'] >= tp_price: outcome = "PROFIT"; profit = tp_pips * lot * 1.0; break
                    else: 
                        if candle['high'] >= sl_price: outcome = "LOSS"; break
                        elif candle['low'] <= tp_price: outcome = "PROFIT"; profit = tp_pips * lot * 1.0; break
                
                trades.append({
                    "Waktu": current_time, "Hasil": outcome, "Profit_USD": round(profit, 2)
                })

    if trades:
        report = pd.DataFrame(trades)
        total_pnl = report['Profit_USD'].sum()
        win_rate = (len(report[report['Hasil'] == 'PROFIT']) / len(report)) * 100
        print("\n" + "="*40)
        print(f"📊 HASIL BACKTEST KITAQUICK PRO (Final)")
        print("="*40)
        print(f"Total Trades     : {len(report)}")
        print(f"Win Rate         : {win_rate:.2f}%")
        print(f"Total Profit/Loss: ${total_pnl:.2f}")
        print("="*40)
    else:
        print("⚠️ Strategi terlalu ketat.")
    mt5.shutdown()

if __name__ == "__main__":
    run_backtest_with_pnl(days=14, lot=0.1)