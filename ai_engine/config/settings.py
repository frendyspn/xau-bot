import MetaTrader5 as mt5
import os

MT5_LOGIN = 61170951            # Ganti dengan nomor akun Anda
MT5_PASSWORD = "!kMGIZzP7"   # Ganti dengan password
MT5_SERVER = "FinexBisnisSolusi-Demo"     # Contoh: "Exness-MT5Real"
SYMBOL = "XAUUSD"                
TIMEFRAME = mt5.TIMEFRAME_M15    
LOT_SIZE = 0.01                  
MAGIC_NUMBER = 202403            

STOP_LOSS_PIPS = 300             # 3 poin emas
TAKE_PROFIT_PIPS = 600           # 6 poin emas
MAX_OPEN_TRADES = 1              

FIREBASE_CRED_PATH = os.path.join("config", "firebase_cred.json")
FIREBASE_DB_URL = "https://xaubot-4ceaf-default-rtdb.asia-southeast1.firebasedatabase.app/"
FCM_TOKEN_USER = "dVKmI7BQTUWslk1RMcsY8u:APA91bEZPFzgLZcY22CKdajcWYkguauEbqc7jxtgHSoeMIkBx-cPqVRD4iYzbtHUbVSrVA3aoQ4I1Xy4JmUbII7AZEbL5LfkjbaXml_wX952ed3mAkJfJLU" 

ADX_THRESHOLD = 25               
BB_PERIOD = 20                   
BB_STD = 2