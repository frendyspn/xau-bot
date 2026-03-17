import pytz
from datetime import datetime
# Import settings loe jika diperlukan
# from config import settings 

class MarketFilter:
    def validate_market(self, df):
        try:
            # 1. Cari kolom ADX secara dinamis (Cegah KeyError: 'adx')
            adx_cols = [c for c in df.columns if 'ADX' in c]
            if not adx_cols:
                return False, "Kolom ADX tidak ditemukan di data"
            
            # Ambil nilai ADX terakhir menggunakan nama kolom yang ditemukan
            adx_now = df[adx_cols[0]].iloc[-1]
            
            # 2. Cek apakah market sedang Trending (Misal threshold 25)
            # Gantilah 25 dengan settings.ADX_THRESHOLD jika loe pakai file settings
            is_trending = adx_now > 25 
            
            # 3. Cek Jam Market (Contoh Sesi London jam 14:00 WIB)
            tz_jkt = pytz.timezone('Asia/Jakarta')
            hour_now = datetime.now(tz_jkt).hour
            
            is_correct_session = 14 <= hour_now <= 21
            
            if not is_correct_session:
                return False, "Bukan Sesi London (Wait jam 14:00)"
            
            if not is_trending:
                return False, f"Market Sideways (ADX: {adx_now:.1f})"
                
            return True, "Market OK (London Session & Trending)"
            
        except Exception as e:
            return False, f"Error di Filter: {str(e)}"