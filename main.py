# main.py (Nihai Entegre Versiyon)
# Hem bot döngüsünü hem de web sunucusunu aynı anda çalıştırır.

import threading
from orion.web.server import app # Web sunucusu uygulamasını import et
from orion.logic.main_loop import bot_loop # Bot döngüsünü yeni yerinden import et

if __name__ == "__main__":
    print("--- Proje Orion v2 Entegre Sistem Başlatılıyor ---")
    
    # 1. Bot döngüsünü bir arka plan thread'inde (görevinde) başlat
    print("Bot mantığı arka planda başlatılıyor...")
    bot_thread = threading.Thread(target=bot_loop, daemon=True)
    bot_thread.start()
    
    # 2. Web sunucusunu ana thread'de (görevde) başlat
    print("Web arayüzü başlatılıyor. Erişim için: http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)