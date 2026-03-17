import time
from datetime import datetime
import pytz
import MetaTrader5 as mt5
from core.mt5_bridge import MT5Bridge
from strategies.scalper_strategy import ScalperStrategy
from services.firebase_svc import FirebaseService
from firebase_admin import db

def main():
    bridge = MT5Bridge()
    if not bridge.connect(): return
    
    fb = FirebaseService()
    strat = ScalperStrategy()
    symbol = "XAUUSD"
    
    # --- SETTINGAN SCALPER ---
    TP_PIPS = 30 # 3 pips
    SL_PIPS = 50 # 5 pips
    COOLDOWN = 180 # 3 menit saja biar sering nembak
    last_trade_time = 0

    print("🚀 SCALPER M1 ENGINE START...")

    while True:
        try:
            # 1. AMBIL DATA M1
            rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 50)
            df = pd.DataFrame(rates)
            
            # 2. CEK SINYAL
            sig, reason, sl_suggest, info = strat.generate_signal(df)
            
            # 3. CEK COOLDOWN & POSISI AKTIF
            now = time.time()
            positions = bridge.get_current_positions()
            
            if sig and (now - last_trade_time) > COOLDOWN and len(positions) < 5:
                print(f"🔥 SCALPER SIGNAL: {sig} | {reason}")
                
                # Eksekusi dengan TP/SL pendek
                ticket = bridge.execute_trade_custom(sig, sl=None, tp=None) # Kita pake pips
                
                if ticket:
                    last_trade_time = now
                    print(f"✅ Scalp Executed: {ticket}")
            
            # Update Dashboard (Pake path berbeda agar tidak tabrakan)
            db.reference('market_stats/scalper').update({
                "last_reason": reason,
                "rsi": info.get('rsi', 0),
                "status": "HUNTING"
            })
            
            time.sleep(10) # Scan tiap 10 detik
        except Exception as e:
            print(f"❌ Error: {e}"); time.sleep(5)

if __name__ == "__main__":
    main()