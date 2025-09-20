# orion/logic/strategy.py (Doğru ve Nihai Versiyon)
# "Savaşçı Kaplumbağa" stratejisinin tüm mantığını içerir.

import pandas as pd
import pandas_ta as ta

from ..config import CONFIG # Yeni config sistemini kullanır
from . import state_manager
from ..api import binance_client

def get_market_data(symbol):
    """Gerekli mum verilerini çeker ve pandas DataFrame olarak hazırlar."""
    klines = binance_client.get_klines(symbol, CONFIG['KLINE_INTERVAL_ENUM'], limit=250)
    if not klines:
        print(f"Hata: {symbol} için mum verisi alınamadı.")
        return None

    df = pd.DataFrame(klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume', 
        'close_time', 'quote_asset_volume', 'number_of_trades', 
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].copy()
    for col in df.columns:
        if col != 'timestamp':
            df[col] = pd.to_numeric(df[col], errors='coerce')
    df.dropna(inplace=True)
            
    return df

def calculate_indicators(df):
    """Verilen DataFrame üzerine gerekli teknik indikatörleri hesaplar."""
    if df is None or df.empty:
        return None
    
    # HATA İÇERMEYEN, TEMEL VE GÜVENİLİR YÖNTEM
    df.ta.sma(length=CONFIG['SMA_PERIOD_LONG'], append=True)
    df.ta.bbands(length=CONFIG['BB_PERIOD'], std=CONFIG['BB_STDDEV'], append=True)
    df.ta.rsi(length=CONFIG['RSI_PERIOD'], append=True)
    df.ta.adx(length=CONFIG['ADX_PERIOD'], append=True)
    
    return df

def evaluate_symbol(symbol, state):
    """
    Belirtilen sembol için alım, satım veya bekleme sinyali üretir.
    """
    position = state['positions'].get(symbol)
    
    if position:
        current_price = binance_client.get_symbol_price(symbol)
        if not current_price: return None 

        highest_price = max(position.get('highest_price', 0), current_price)
        state['positions'][symbol]['highest_price'] = highest_price

        trailing_stop_price = highest_price * (1 - CONFIG['TRAILING_STOP_PCT'])
        
        if current_price < trailing_stop_price:
            print(f"!!! SAT SİNYALİ (Trailing Stop): {symbol} | Mevcut Fiyat: {current_price} | Stop Fiyatı: {trailing_stop_price}")
            return {'symbol': symbol, 'action': 'SELL', 'price': current_price, 'reason': 'Trailing Stop'}
        
        return None
    else:
        df = get_market_data(symbol)
        df = calculate_indicators(df)
        
        if df is None or df.empty: return None

        bb_lower_col_name = f"BBL_{CONFIG['BB_PERIOD']}_{CONFIG['BB_STDDEV']}"
        bb_lower_col_name_weird = f"{bb_lower_col_name}_{CONFIG['BB_STDDEV']}"
        rsi_col_name = f"RSI_{CONFIG['RSI_PERIOD']}"
        sma_long_col_name = f"SMA_{CONFIG['SMA_PERIOD_LONG']}"
        adx_col_name = f"ADX_{CONFIG['ADX_PERIOD']}"
        
        required_cols = {
            "bb_lower": [bb_lower_col_name_weird, bb_lower_col_name, bb_lower_col_name.replace('.0', '')],
            "rsi": [rsi_col_name], "sma_long": [sma_long_col_name], "adx": [adx_col_name]
        }
        
        found_cols = {}
        for key, possible_names in required_cols.items():
            found = False
            for name in possible_names:
                if name in df.columns:
                    found_cols[key] = name
                    found = True
                    break
            if not found:
                # Bu mesajın artık görünmemesi gerekiyor.
                print(f"Kalıcı Hata: {symbol} için '{key}' indikatörü (beklenen isimler: {possible_names}) hesaplanamadı.")
                return None
        
        last = df.iloc[-1]
        
        is_market_ranging = last[found_cols["adx"]] < CONFIG['ADX_THRESHOLD']
        is_uptrend = last['close'] > last[found_cols["sma_long"]]
        is_price_at_lower_band = last['close'] <= last[found_cols["bb_lower"]]
        is_rsi_oversold = last[found_cols["rsi"]] < CONFIG['RSI_OVERSOLD']
        
        if is_market_ranging and is_uptrend and is_price_at_lower_band and is_rsi_oversold:
            current_price = last['close']
            print(f"!!! AL SİNYALİ: {symbol} | Fiyat: {current_price} | RSI: {last[found_cols['rsi']]:.2f} | ADX: {last[found_cols['adx']]:.2f}")
            return {'symbol': symbol, 'action': 'BUY', 'price': current_price, 'reason': 'Strateji Koşulları Sağlandı'}
            
        return None