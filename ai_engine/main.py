import time
import requests
import pandas as pd
from datetime import datetime, timedelta
import pytz
import traceback
from core.mt5_bridge import MT5Bridge
from core.data_fetcher import DataFetcher
from core.filters import MarketFilter
from strategies.trend_following import TrendFollowingStrategy
from strategies.asia_scalper import AsiaScalperStrategy
from strategies.pulse_scalper import PulseScalperStrategy
from strategies.smc_strategy import SMCStrategy
from strategies.structure_sniper import StructureSniperStrategy 
from services.firebase_svc import FirebaseService
from firebase_admin import db
import MetaTrader5 as mt5

print("--- Memulai Script Bot KITAQUICK PRO (Ultra Edition) ---")

# Variabel Global
last_trade_time = None
last_news_update = None

def get_high_impact_news(tz_jkt):
    try:
        url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
        response = requests.get(url, timeout=10)
        data = response.json()
        today_str = datetime.now(tz_jkt).strftime('%Y-%m-%d')
        danger_slots = []
        for event in data:
            if event['country'] == 'USD' and event['impact'] == 'High':
                event_dt_utc = datetime.fromisoformat(event['date'])
                event_dt_jkt = event_dt_utc.astimezone(tz_jkt)
                if event_dt_jkt.strftime('%Y-%m-%d') == today_str:
                    danger_slots.append({"time": event_dt_jkt, "title": event['title']})
        return danger_slots
    except: return []

def is_news_danger(now_jkt, news_list):
    for news in news_list:
        diff = (news['time'] - now_jkt).total_seconds() / 60
        if -15 <= diff <= 30: return news['title']
    return None

def sync_pyramid_positions(bridge, new_sig, new_sl, new_tp):
    try:
        active_pos = bridge.get_current_positions()
        if not active_pos: return
        new_type = 0 if new_sig == "BUY" else 1 
        for pos in active_pos:
            if pos.type != new_type: continue 
            should_update = False
            if new_type == 0:
                if new_sl > pos.sl: should_update = True
            else:
                if new_sl < pos.sl or pos.sl == 0: should_update = True
            if should_update:
                bridge.modify_position(pos.ticket, sl=new_sl, tp=new_tp)
    except: pass

def main():
    global last_trade_time, last_news_update
    bridge = MT5Bridge()
    if not bridge.connect(): return
    
    fb = FirebaseService()
    fetcher = DataFetcher()
    
    strat_smc = SMCStrategy()
    strat_sniper = StructureSniperStrategy()
    strat_pulse = PulseScalperStrategy()
    strat_trend = TrendFollowingStrategy()
    strat_asia = AsiaScalperStrategy()

    tz_jkt = pytz.timezone('Asia/Jakarta')
    today_news = []

    while True:
        try:
            now_jkt = datetime.now(tz_jkt)
            print(f"\n[{now_jkt.strftime('%H:%M:%S')}] 🔍 Analisa Mulai...")

            if last_news_update is None or (now_jkt - last_news_update).total_seconds() > 14400:
                today_news = get_high_impact_news(tz_jkt)
                last_news_update = now_jkt

            fb.send_heartbeat()
            bot_settings = db.reference('bot_settings').get() or {}
            if not fb.get_bot_status():
                print("⚠️ STANDBY (Bot is OFF)"); time.sleep(30); continue

            active_news = is_news_danger(now_jkt, today_news)
            if active_news:
                db.reference('market_stats').update({"bot_reason": f"🛑 NEWS: {active_news}"})
                time.sleep(60); continue

            rates_m15 = mt5.copy_rates_from_pos("XAUUSD", mt5.TIMEFRAME_M15, 0, 100)
            rates_h1 = mt5.copy_rates_from_pos("XAUUSD", mt5.TIMEFRAME_H1, 0, 100)
            
            if rates_m15 is None or rates_h1 is None:
                print("⚠️ Gagal tarik data MT5"); time.sleep(10); continue

            df_m15 = pd.DataFrame(rates_m15)
            df_h1 = pd.DataFrame(rates_h1)

            # --- 3. ANALISA BIAS H1 (REPORT ONLY) ---
            df_h1['ema50'] = df_h1['close'].ewm(span=50, adjust=False).mean()
            h1_close = df_h1['close'].iloc[-1]
            h1_ema = df_h1['ema50'].iloc[-1]
            h1_bias = "BULLISH" if h1_close > h1_ema else "BEARISH"

            # --- 4. ANALISA STRATEGI M15 ---
            strategy_reports = {}
            sig_m15, smc_reason, ob_val, struct, fvg_type, smc_data = strat_smc.generate_signal(df_m15)
            
            fvg_top = smc_data['fvg'].get('top', 0)
            fvg_bottom = smc_data['fvg'].get('bottom', 0)
            fvg_info = f"FVG:{fvg_type}({fvg_bottom:.2f}-{fvg_top:.2f})" if fvg_type != "NONE" else "FVG:NO"
            
            # CEK APAKAH COUNTER TREND UNTUK WARNING
            is_aligned = True
            if sig_m15:
                is_aligned = (sig_m15 == "BUY" and h1_bias == "BULLISH") or (sig_m15 == "SELL" and h1_bias == "BEARISH")
            
            h1_label = f"H1:{h1_bias}" if is_aligned else f"⚠️ H1:{h1_bias} (COUNTER)"
            combined_reasoning = f"{h1_label} | {smc_data['reasoning']} | {fvg_info}"
            print(f"📊 Bias H1: {h1_bias} | M15 Status: {smc_data['reasoning']}")

            db.reference('market_stats/smc_params').update({
                "structure": struct, 
                "reasoning": combined_reasoning,
                "points": smc_data.get('points', {})
            })

            # --- 5. SINYAL SELECTION (NO FILTER BLOCKING) ---
            positions = bridge.get_current_positions()
            num_pos = len(positions)
            max_pos = bot_settings.get('max_open_pos', 3)
            
            sn_sig, sn_reason, sn_sl, sn_tp = None, "Wait", 0, 0
            if bot_settings.get('use_sniper', True):
                sn_sig, sn_reason, sn_sl, sn_tp = strat_sniper.generate_signal(df_m15)
                strategy_reports["sniper"] = f"🎯 {sn_reason}"

            final_sig, mode = None, "WAIT"
            if sn_sig:
                final_sig, mode = sn_sig, "SNIPER"
            elif num_pos == 0 and bot_settings.get('use_pulse', True):
                p_sig, p_reason, p_tp, p_sl = strat_pulse.generate_signal(df_m15)
                if p_sig: final_sig, mode = p_sig, "PULSE"

            db.reference('strategy_reports').update(strategy_reports)
            
            # --- 6. EKSEKUSI TANPA FILTER TREND ---
            if final_sig and num_pos < max_pos:
                can_trade = True
                if mode != "SNIPER" and last_trade_time:
                    if (datetime.now() - last_trade_time).total_seconds() / 60 < bot_settings.get('cooldown_minutes', 30):
                        can_trade = False

                if can_trade:
                    log_type = "🚀 [ALIGNED]" if is_aligned else "🔥 [COUNTER]"
                    print(f"{log_type} EXECUTE {mode} {final_sig}")
                    
                    ticket = bridge.execute_trade_custom(final_sig, sl=sn_sl if mode=="SNIPER" else None)
                    
                    if ticket:
                        if mode == "SNIPER":
                            sync_pyramid_positions(bridge, final_sig, sn_sl, sn_tp)
                        last_trade_time = datetime.now()
                        fb.send_notification(f"🚨 {mode} {final_sig}", f"Trend H1: {h1_bias} {'(Counter)' if not is_aligned else ''}")

            time.sleep(60)
        except Exception as e:
            print(f"❌ Error: {e}"); traceback.print_exc(); time.sleep(10)

if __name__ == "__main__":
    main()