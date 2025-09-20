# orion/logic/main_loop.py
import time
import datetime
from ..config import CONFIG
from . import state_manager, strategy
from ..api import binance_client

def bot_loop():
    print(f"Takip edilen semboller: {CONFIG['TARGET_SYMBOLS']}")
    print(f"Döngü bekleme süresi: {CONFIG['LOOP_INTERVAL_SECONDS']} saniye")
    print("Bot döngüsü başladı. Sistemi durdurmak için terminalde CTRL+C'ye basın.")
    
    while True:
        try:
            cycle_start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"\n--- Yeni Döngü Başlıyor [{cycle_start_time}] ---")
            
            current_state = state_manager.load_state()
            
            positions_to_close = []
            if current_state['positions']:
                current_price_cache = {symbol: binance_client.get_symbol_price(symbol) for symbol in current_state['positions']}
                
                for symbol, pos_data in list(current_state['positions'].items()):
                    price = current_price_cache.get(symbol)
                    if not price: continue

                    tp = pos_data.get('take_profit')
                    sl = pos_data.get('stop_loss')
                    reason = None
                    
                    if tp and price >= tp: reason = 'Take Profit'
                    elif sl and price <= sl: reason = 'Stop Loss'
                    else:
                        highest_price = max(pos_data.get('highest_price', 0), price)
                        current_state['positions'][symbol]['highest_price'] = highest_price
                        trailing_stop_price = highest_price * (1 - CONFIG['TRAILING_STOP_PCT'])
                        if price < trailing_stop_price: reason = 'Trailing Stop'
                    
                    if reason:
                        positions_to_close.append({'symbol': symbol, 'price': price, 'reason': reason})

            for signal in positions_to_close:
                pos_data = current_state['positions'][signal['symbol']]
                pnl = (signal['price'] - pos_data['entry_price']) * pos_data['quantity']
                current_state['stats']['total_pnl_usd'] += pnl
                if pnl > 0: current_state['stats']['win_count'] += 1
                else: current_state['stats']['loss_count'] += 1
                
                # K/Z Geçmişini Kaydet
                history_entry = {
                    "timestamp": datetime.datetime.utcnow().isoformat(),
                    "cumulative_pnl": current_state['stats']['total_pnl_usd']
                }
                current_state['stats']['pnl_history'].append(history_entry)

                print(f"PAPER-TRADE-SELL: {signal['symbol']} @ {signal['price']:.2f} ({signal['reason']}) satıldı. PNL: ${pnl:.2f}")
                del current_state['positions'][signal['symbol']]
            
            for symbol in CONFIG['TARGET_SYMBOLS']:
                if symbol not in current_state['positions']:
                    signal = strategy.evaluate_symbol(symbol, current_state)
                    if signal and signal['action'] == 'BUY':
                        quantity = CONFIG['TRADE_QUANTITY_USDT'] / signal['price']
                        current_state['positions'][symbol] = {'entry_price': signal['price'], 'quantity': quantity, 'highest_price': signal['price']}
                        print(f"PAPER-TRADE-BUY (Auto): {quantity:.6f} {symbol} @ {signal['price']:.2f} fiyattan alındı.")
            
            state_manager.save_state(current_state)
        except Exception as e:
            print(f"!!! KRİTİK HATA: Döngüde bir hata oluştu: {e}")
            time.sleep(15)
            
        time.sleep(CONFIG['LOOP_INTERVAL_SECONDS'])