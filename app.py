from flask import Flask, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app) 

@app.route('/tasas')
def obtener_tasas():
    url_p2p = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
    payload = {
        "fiat": "VES", "page": 1, "rows": 1, "tradeType": "SELL",
        "asset": "USDT", "countries": [], "payTypes": ["BancoDeVenezuela"], "publisherType": None
    }
    headers = {"Content-Type": "application/json"}
    
    precio_p2p = None
    try:
        res_p2p = requests.post(url_p2p, json=payload, headers=headers)
        precio_p2p = res_p2p.json()['data'][0]['adv']['price']
    except:
        pass

    url_bcv = "https://www.bcv.org.ve/"
    precio_bcv = None
    try:
        res_bcv = requests.get(url_bcv, verify=False, timeout=10)
        soup = BeautifulSoup(res_bcv.text, 'html.parser')
        dolar_div = soup.find('div', id='dolar')
        if dolar_div:
            texto_bcv = dolar_div.find('strong').text.strip().replace(',', '.')
            precio_bcv = float(texto_bcv)
    except:
        pass
        
    # Calculamos la Tasa de Intervención (BCV + 0.5%)
    tasa_intervencion = round(precio_bcv * 1.005, 4) if precio_bcv else None

    return jsonify({
        "p2p": precio_p2p, 
        "bcv": precio_bcv,
        "tasa_intervencion": tasa_intervencion
    })

if __name__ == '__main__':
    app.run(port=5000)
