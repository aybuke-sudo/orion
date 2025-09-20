# orion/api/binance_client.py

import os
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# .env dosyasındaki değişkenleri yükle
load_dotenv()

# API anahtarlarını ortam değişkenlerinden güvenli bir şekilde al
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Anahtarların .env dosyasında tanımlı olup olmadığını kontrol et
if not api_key or not api_secret:
    raise ValueError("Hata: BINANCE_API_KEY ve BINANCE_API_SECRET .env dosyasında ayarlanmalıdır.")

# Binance client'ı oluştur. Bu client, tüm API istekleri için kullanılacak.
try:
    client = Client(api_key, api_secret)
    # Hesabın çalıştığını doğrulamak için küçük bir test sorgusu
    client.get_account_status()
    print("Binance Client başarıyla başlatıldı ve hesap durumu doğrulandı.")
except BinanceAPIException as e:
    print(f"Binance API'sine bağlanırken hata oluştu: {e}")
    client = None
except Exception as e:
    print(f"Bilinmeyen bir hata oluştu: {e}")
    client = None


def get_account_balance(asset='USDT'):
    """Belirtilen varlığın (asset) serbest bakiyesini döner."""
    if not client:
        print("Binance client başlatılamadığı için bakiye alınamıyor.")
        return 0.0
        
    try:
        balance_info = client.get_asset_balance(asset=asset)
        return float(balance_info['free']) if balance_info else 0.0
    except BinanceAPIException as e:
        print(f"Hata: {asset} bakiyesi alınamadı. {e}")
        return 0.0
    except Exception as e:
        print(f"Bakiye sorgulanırken genel bir hata oluştu: {e}")
        return 0.0

def get_symbol_price(symbol):
    """Belirtilen sembolün (örn: 'BTCUSDT') anlık fiyatını döner."""
    if not client:
        print("Binance client başlatılamadığı için fiyat alınamıyor.")
        return None

    try:
        ticker = client.get_symbol_ticker(symbol=symbol)
        return float(ticker['price'])
    except BinanceAPIException as e:
        print(f"Hata: {symbol} fiyatı alınamadı. {e}")
        return None
    except Exception as e:
        print(f"Fiyat sorgulanırken genel bir hata oluştu: {e}")
        return None

def get_klines(symbol, interval, limit=100):
    """Belirtilen sembol için mum verilerini (Klines) döner."""
    if not client:
        print("Binance client başlatılamadığı için mum verisi alınamıyor.")
        return []
        
    try:
        # Gelen veri formatı: [ open_time, open, high, low, close, ... ]
        klines = client.get_klines(symbol=symbol, interval=interval, limit=limit)
        return klines
    except BinanceAPIException as e:
        print(f"Hata: {symbol} için mum verisi alınamadı. {e}")
        return []
    except Exception as e:
        print(f"Mum verisi sorgulanırken genel bir hata oluştu: {e}")
        return []

# Bu dosya doğrudan çalıştırıldığında bir test yapar
if __name__ == '__main__':
    print("\n--- Binance Client Test Modu ---")
    if client:
        # USDT Bakiyesini Test Et
        usdt_balance = get_account_balance('USDT')
        print(f"Mevcut USDT Bakiyesi: {usdt_balance}")

        # BTC Fiyatını Test Et
        btc_price = get_symbol_price('BTCUSDT')
        if btc_price:
            print(f"Anlık BTCUSDT Fiyatı: {btc_price}")
        
        # ETH Fiyatını Test Et
        eth_price = get_symbol_price('ETHUSDT')
        if eth_price:
            print(f"Anlık ETHUSDT Fiyatı: {eth_price}")
    else:
        print("Testler çalıştırılamadı. Client başlatılamadı.")