# orion/config.py
# Bu dosya, artık ayarları tutmuyor.
# Bunun yerine, config.json dosyasını okuyup programın kullanımına sunuyor.

import json

def load_config():
    """config.json dosyasını okur ve ayarları bir sözlük olarak döndürür."""
    try:
        with open('config.json', 'r') as f:
            config_data = json.load(f)
        
        # Binance kütüphanesinin beklediği KLINE_INTERVAL formatını manuel olarak ekleyelim.
        # JSON'da "5m" olarak saklamak, web arayüzü için daha kolaydır.
        # Not: Bu, Client sınıfının import edilmesini gerektirir.
        from binance.client import Client
        intervals = {
            "1m": Client.KLINE_INTERVAL_1MINUTE,
            "3m": Client.KLINE_INTERVAL_3MINUTE,
            "5m": Client.KLINE_INTERVAL_5MINUTE,
            "15m": Client.KLINE_INTERVAL_15MINUTE,
            "30m": Client.KLINE_INTERVAL_30MINUTE,
            "1h": Client.KLINE_INTERVAL_1HOUR
        }
        config_data['KLINE_INTERVAL_ENUM'] = intervals.get(config_data['KLINE_INTERVAL'], Client.KLINE_INTERVAL_5MINUTE)

        return config_data
    except FileNotFoundError:
        raise SystemExit("Hata: 'config.json' dosyası bulunamadı. Lütfen oluşturun.")
    except json.JSONDecodeError:
        raise SystemExit("Hata: 'config.json' dosyası hatalı formatlanmış.")

# Program başladığında ayarları bir kere yükleyip CONFIG değişkenine atıyoruz.
# Diğer dosyalar bu değişkeni import ederek kullanacak.
CONFIG = load_config()