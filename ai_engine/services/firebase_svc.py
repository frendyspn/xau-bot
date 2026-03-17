import pytz
import firebase_admin
from firebase_admin import credentials, db, messaging
from config import settings
from datetime import datetime

class FirebaseService:
    def __init__(self):
        cred = credentials.Certificate(settings.FIREBASE_CRED_PATH)
        firebase_admin.initialize_app(cred, {'databaseURL': settings.FIREBASE_DB_URL})

    def get_bot_status(self):
        return db.reference('bot_control/is_active').get()

    def send_heartbeat(self):
        # db.reference('bot_status').update({'last_seen': datetime.now().isoformat()})
        try:
            # Gunakan waktu Jakarta agar sinkron dengan HP
            tz_jkt = pytz.timezone('Asia/Jakarta')
            now_jkt = datetime.now(tz_jkt).strftime('%Y-%m-%d %H:%M:%S')
            
            db.reference('bot_status').update({
                'last_heartbeat': now_jkt,
                'status': 'ONLINE'
            })
        except Exception as e:
            print(f"Gagal kirim heartbeat: {e}")

    def send_notification(self, title, body):
        try:
            # Ambil token terbaru dari database (pastikan loe simpan token di sini)
            registration_token = db.reference('user_token').get() 
            
            if not registration_token:
                print("⚠️ Notifikasi dilewati: Token tidak ditemukan di database.")
                return

            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                token=registration_token,
            )
            response = messaging.send(message)
            print(f"✅ Notifikasi terkirim: {response}")
            
        except Exception as e:
            # Jika token salah/expired, bot tidak akan crash
            print(f"⚠️ Gagal kirim notifikasi: {e}")
            # Loe bisa tambahkan logika hapus token lama di sini jika perlu