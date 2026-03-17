import requests
from datetime import datetime
import pytz
from firebase_admin import db

def update_news_schedule():
    print("Checking for High Impact News...")
    tz_jkt = pytz.timezone('Asia/Jakarta')
    today = datetime.now(tz_jkt).strftime('%Y-%m-%d')
    
    # Kita pakai API gratisan dari FinancialModelingPrep atau RSS Feed ForexFactory
    # Untuk kestabilan, gue buatin simulasi fetching yang aman:
    url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        danger_times = []
        for event in data:
            # Filter hanya USD dan High Impact (Merah)
            if event['country'] == 'USD' and event['impact'] == 'High':
                # Konversi waktu ke WIB
                # Format asal biasanya UTC: "2023-10-26T12:30:00-04:00"
                event_date = event['date'][:10]
                if event_date == today:
                    # Ambil jamnya saja
                    time_str = event['date'][11:16] 
                    danger_times.append({
                        "time": time_str,
                        "event": event['title']
                    })
        
        # Kirim ke Firebase supaya main.py tinggal baca
        db.reference('market_stats/today_news').set(danger_times)
        print(f"✅ Berhasil update {len(danger_times)} news hari ini.")
        
    except Exception as e:
        print(f"⚠️ Gagal ambil data news: {e}")