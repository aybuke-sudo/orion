# orion/logic/state_manager.py
import json
from ..config import CONFIG

def get_default_state():
    """Yeni bir state dosyası için varsayılan yapıyı oluşturur."""
    return {
        "positions": {},
        "stats": {
            "total_pnl_usd": 0.0,
            "win_count": 0,
            "loss_count": 0,
            "pnl_history": [] # K/Z geçmişi için yeni liste
        }
    }

def load_state():
    """Mevcut durumu state dosyasından yükler. Dosya yoksa, yenisini oluşturur."""
    try:
        with open(CONFIG['STATE_FILE_PATH'], 'r') as f:
            state = json.load(f)
        
        # Yüklenen state içinde varsayılan anahtarlar eksikse ekle (geriye dönük uyumluluk için)
        default_state = get_default_state()
        if 'stats' not in state:
             state['stats'] = default_state['stats']
        if 'pnl_history' not in state['stats']:
            state['stats']['pnl_history'] = default_state['stats']['pnl_history']
            
        return state
    except (FileNotFoundError, json.JSONDecodeError):
        return get_default_state()
    except Exception as e:
        print(f"State yüklenirken beklenmedik bir hata oluştu: {e}")
        return get_default_state()

def save_state(state):
    """Verilen state'i dosyaya JSON formatında kaydeder."""
    try:
        with open(CONFIG['STATE_FILE_PATH'], 'w') as f:
            json.dump(state, f, indent=4)
    except Exception as e:
        print(f"Hata: State dosyasına kayıt yapılamadı! Hata: {e}")