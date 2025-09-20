# diagnose.py
# Bu betik, indikatör hesaplama sorununu teşhis etmek için kullanılır.

import pandas as pd
import pandas_ta as ta

# Ana projemizdeki modülleri import edebilmek için bu gerekli
import sys
sys.path.append('.')

from orion import config
from orion.api import binance_client

def get_market_data(symbol):
    """strategy.py'daki fonksiyonun aynısı."""
    klines = binance_client.get_klines(symbol, config.KLINE_INTERVAL, limit=250)
    if not klines:
        print(f"HATA: {symbol} için mum verisi alınamadı.")
        return None

    df = pd.DataFrame(klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume', 
        'close_time', 'quote_asset_volume', 'number_of_trades', 
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].copy()
    for col in df.columns:
        if col != 'timestamp':
            df[col] = pd.to_numeric(df[col], errors='coerce') # Hatalı veriyi NaN yapar
            
    # Herhangi bir satırda NaN (boş veri) var mı kontrol et
    if df.isnull().values.any():
        print("UYARI: Veri içinde 'NaN' bulundu. Sorunlu satırlar:")
        print(df[df.isnull().any(axis=1)])
        df.dropna(inplace=True) # Sorunlu satırları temizle
        print("Sorunlu satırlar temizlendi.")

    return df

print("--- Proje Orion Teşhis Aracı Başlatıldı ---")
test_symbol = 'BTCUSDT'
print(f"Test edilen sembol: {test_symbol}")

# 1. Adım: Piyasadan veri çek
print("\n[1] Piyasadan veri çekiliyor...")
df = get_market_data(test_symbol)

if df is not None and not df.empty:
    print("Veri başarıyla çekildi.")
    
    # 2. Adım: Veri Çerçevesinin (DataFrame) yapısını incele
    print("\n[2] Veri yapısı (df.info()):")
    df.info()

    print("\n[3] Verinin ilk 5 satırı (df.head()):")
    print(df.head())
    
    # 3. Adım: İndikatörleri hesaplamayı dene
    print("\n[4] İndikatörler hesaplanıyor...")
    try:
        df.ta.sma(length=config.SMA_PERIOD_LONG, append=True)
        df.ta.bbands(length=config.BB_PERIOD, std=config.BB_STDDEV, append=True)
        df.ta.rsi(length=config.RSI_PERIOD, append=True)
        df.ta.adx(length=config.ADX_PERIOD, append=True)
        print("İndikatör hesaplama komutları hatasız çalıştı.")
    except Exception as e:
        print(f"!!!! HESAPLAMA SIRASINDA KRİTİK HATA: {e}")

    # 4. Adım: Hesaplama sonrası DataFrame'in son durumunu raporla
    print("\n[5] Hesaplama sonrası DataFrame sütunları:")
    print(df.columns.to_list())

    print("\n[6] Hesaplama sonrası verinin son 5 satırı (df.tail()):")
    print(df.tail())
else:
    print("Teşhis başarısız: Piyasadan veri çekilemedi veya veri boş.")

print("\n--- Teşhis Tamamlandı ---")