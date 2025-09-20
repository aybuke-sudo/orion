# orion/web/server.py
import json
import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify
from ..logic import state_manager
from ..api import binance_client

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

def get_config():
    with open('config.json', 'r') as f: return json.load(f)

@app.route('/')
def index():
    return render_template('index.html', state=state_manager.load_state(), config=get_config())

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    with open('config.json', 'r') as f: config_data = json.load(f)
    if request.method == 'POST':
        for key in config_data:
            if key in request.form:
                value_type = type(config_data[key])
                if value_type == list: continue
                try: config_data[key] = value_type(request.form[key])
                except ValueError: print(f"Uyarı: '{key}' için hatalı veri tipi.")
        with open('config.json', 'w') as f: json.dump(config_data, f, indent=4)
        return redirect(url_for('settings'))
    return render_template('settings.html', config=config_data)

@app.route('/api/state')
def api_state():
    return jsonify(state_manager.load_state())

@app.route('/trade', methods=['POST'])
def trade():
    current_state = state_manager.load_state()
    try:
        symbol = request.form['symbol']
        action = request.form['action']

        if action == 'BUY_OR_UPDATE':
            new_quantity_str = request.form.get('quantity')
            tp_str = request.form.get('take_profit')
            sl_str = request.form.get('stop_loss')
            new_quantity = float(new_quantity_str) if new_quantity_str else 0.0
            new_tp = float(tp_str) if tp_str else None
            new_sl = float(sl_str) if sl_str else None
            if symbol in current_state['positions']:
                pos = current_state['positions'][symbol]
                if new_quantity > 0:
                    price = binance_client.get_symbol_price(symbol)
                    if not price: return redirect(url_for('index'))
                    old_total_value = pos['quantity'] * pos['entry_price']
                    new_total_value = new_quantity * price
                    total_quantity = pos['quantity'] + new_quantity
                    pos['entry_price'] = (old_total_value + new_total_value) / total_quantity
                    pos['quantity'] = total_quantity
                if new_tp: pos['take_profit'] = new_tp
                if new_sl: pos['stop_loss'] = new_sl
            else:
                if new_quantity <= 0: return redirect(url_for('index'))
                price = binance_client.get_symbol_price(symbol)
                if price:
                    current_state['positions'][symbol] = {
                        'entry_price': price, 'quantity': new_quantity, 'highest_price': price,
                        'take_profit': new_tp, 'stop_loss': new_sl,
                    }
        elif action == 'SELL':
            if symbol in current_state['positions']:
                price = binance_client.get_symbol_price(symbol)
                if price:
                    pos_data = current_state['positions'][symbol]
                    pnl = (price - pos_data['entry_price']) * pos_data['quantity']
                    current_state['stats']['total_pnl_usd'] += pnl
                    if pnl > 0: current_state['stats']['win_count'] += 1
                    else: current_state['stats']['loss_count'] += 1
                    # K/Z Geçmişini Kaydet
                    history_entry = {
                        "timestamp": datetime.datetime.utcnow().isoformat(),
                        "cumulative_pnl": current_state['stats']['total_pnl_usd']
                    }
                    current_state['stats']['pnl_history'].append(history_entry)
                    print(f"POZİSYON KAPATILDI: {symbol} @ {price}. PNL: ${pnl:.2f}")
                    del current_state['positions'][symbol]
    
    except Exception as e:
        print(f"KRİTİK HATA (/trade): {e}")

    state_manager.save_state(current_state)
    return redirect(url_for('index'))