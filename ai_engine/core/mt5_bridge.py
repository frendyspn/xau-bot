import MetaTrader5 as mt5
from config import settings

class MT5Bridge:
    def __init__(self):
        self.symbol = settings.SYMBOL
        self.magic = settings.MAGIC_NUMBER

    def connect(self):
        if not mt5.initialize(): return False
        return mt5.login(settings.MT5_LOGIN, password=settings.MT5_PASSWORD, server=settings.MT5_SERVER)

    def get_current_positions(self):
        pos = mt5.positions_get(symbol=self.symbol)
        return pos if pos else []

    def execute_trade(self, action):
        tick = mt5.symbol_info_tick(self.symbol)
        point = mt5.symbol_info(self.symbol).point
        
        if action == "BUY":
            # Pengali 10 biasanya untuk broker 5 digit agar pips sesuai
            tp = tick.ask + (settings.TAKE_PROFIT_PIPS * point * 10)
            sl = tick.ask - (settings.STOP_LOSS_PIPS * point * 10)
            t_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
        else:
            tp = tick.bid - (settings.TAKE_PROFIT_PIPS * point * 10)
            sl = tick.bid + (settings.STOP_LOSS_PIPS * point * 10)
            t_type = mt5.ORDER_TYPE_SELL
            price = tick.bid

        request = {
            "action": mt5.TRADE_ACTION_DEAL, 
            "symbol": self.symbol, 
            "volume": settings.LOT_SIZE,
            "type": t_type, 
            "price": price, 
            "sl": sl, 
            "tp": tp, 
            "magic": self.magic,
            "comment": "KitaQuick Pro", 
            "type_time": mt5.ORDER_TIME_GTC, 
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return mt5.order_send(request)

    def apply_trailing_stop(self, trail_pips=150, activation_pips=200):
        """
        Menggeser SL otomatis untuk mengunci profit.
        trail_pips: Jarak SL dari harga sekarang (150 pips = $1.5 di emas)
        activation_pips: Minimal profit sebelum trailing aktif
        """
        positions = self.get_current_positions()
        if not positions:
            return

        point = mt5.symbol_info(self.symbol).point
        tick = mt5.symbol_info_tick(self.symbol)

        for pos in positions:
            # Pastikan hanya mengelola posisi milik bot ini (Magic Number)
            if pos.magic != self.magic:
                continue

            if pos.type == mt5.ORDER_TYPE_BUY:
                # Hitung profit saat ini dalam poin
                current_profit_points = (tick.bid - pos.price_open) / point
                new_sl = tick.bid - (trail_pips * point * 10)
                
                # Cek aktivasi (Profit > 200 pips) dan pastikan SL baru lebih tinggi dari SL lama
                if current_profit_points > (activation_pips * 10):
                    if pos.sl == 0 or new_sl > pos.sl:
                        self._modify_position(pos.ticket, new_sl, pos.tp)
                        
            elif pos.type == mt5.ORDER_TYPE_SELL:
                current_profit_points = (pos.price_open - tick.ask) / point
                new_sl = tick.ask + (trail_pips * point * 10)
                
                if current_profit_points > (activation_pips * 10):
                    if pos.sl == 0 or new_sl < pos.sl:
                        self._modify_position(pos.ticket, new_sl, pos.tp)

    def _modify_position(self, ticket, sl, tp):
        """Helper untuk mengirim perintah ubah SL/TP ke MT5"""
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "sl": sl,
            "tp": tp,
        }
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Gagal update SL: {result.comment}")
        else:
            print(f"✅ Trailing Stop: SL posisi #{ticket} berhasil digeser.")

    def close_all_positions(self):
        """Menutup semua posisi yang sedang terbuka"""
        positions = self.get_current_positions()
        for pos in positions:
            tick = mt5.symbol_info_tick(self.symbol)
            type_close = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
            price_close = tick.bid if pos.type == mt5.ORDER_TYPE_BUY else tick.ask
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": self.symbol,
                "volume": pos.volume,
                "type": type_close,
                "position": pos.ticket,
                "price": price_close,
                "magic": self.magic,
                "comment": "Close All by Agent",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            mt5.order_send(request)
        print("✅ Semua posisi telah ditutup.")

    def execute_trade_custom(self, action, sl, tp):
        """
        Eksekusi trade dengan harga SL dan TP yang ditentukan langsung 
        oleh strategi (cocok untuk Asia Scalper).
        """
        tick = mt5.symbol_info_tick(self.symbol)
        
        if action == "BUY":
            t_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
        else:
            t_type = mt5.ORDER_TYPE_SELL
            price = tick.bid

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": settings.LOT_SIZE,
            "type": t_type,
            "price": price,
            "sl": float(sl), # Harga SL dari strategi
            "tp": float(tp), # Harga TP dari strategi
            "magic": self.magic,
            "comment": "Asia Scalper Custom",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Gagal Custom Trade: {result.comment}")
        return result

    def get_daily_profit(self):
        """Menghitung total profit/loss dari trade yang sudah ditutup hari ini"""
        from datetime import datetime
        
        # Tentukan rentang waktu hari ini (00:00 sampai sekarang)
        now = datetime.now()
        start_of_day = datetime(now.year, now.month, now.day, 0, 0, 0)
        end_of_day = datetime(now.year, now.month, now.day, 23, 59, 59)
        
        # Ambil riwayat trading (deals) dari MT5
        history_deals = mt5.history_deals_get(start_of_day, end_of_day)
        
        if history_deals is None or len(history_deals) == 0:
            return 0.0

        total_profit = 0.0
        for deal in history_deals:
            # Hanya hitung deal yang menutup posisi (DEAL_ENTRY_OUT)
            # Dan pastikan Magic Number-nya cocok dengan bot loe
            if deal.magic == self.magic:
                # Profit + Komisi + Swap (agar akurat sesuai saldo)
                total_profit += deal.profit + deal.commission + deal.swap
                
        return total_profit