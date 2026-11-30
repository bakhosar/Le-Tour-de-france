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
        "fiat": "VES",
        "page": 1,
        "rows": 10,
        "tradeType": "SELL",
        "asset": "USDT",
        "countries": [],
        "payTypes": ["BancoDeVenezuela"],
        "publisherType": "merchant",  # Solo comerciantes verificados
        "transAmount": "1000000"      # Monto mínimo de 1.000.000 Bs
    }
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Origin": "https://p2p.binance.com",
        "Referer": "https://p2p.binance.com/es/trade/sell/USDT?fiat=VES&payment=BancoDeVenezuela"
    }
    
    precio_p2p = None
    try:
        res_p2p = requests.post(url_p2p, json=payload, headers=headers, timeout=10)
        res_p2p.raise_for_status()
        datos_p2p = res_p2p.json().get('data', [])
        
        # Filtrar anuncios que NO sean promocionados
        anuncios_normales = [
            float(ad['adv']['price'])
            for ad in datos_p2p
            if not ad.get('privilegeDesc')
        ]
        
        if anuncios_normales:
            # Promedio de los primeros 3 anuncios reales (o menos si hay pocos)
            top_3 = anuncios_normales[:3]
            precio_p2p = f"{sum(top_3) / len(top_3):.2f}"
        elif datos_p2p:
            precio_p2p = datos_p2p[0]['adv']['price']
    except Exception as e:
        print(f"Error consultando Binance P2P: {e}")

    url_bcv = "https://www.bcv.org.ve/"
    precio_bcv = None
    try:
        res_bcv = requests.get(url_bcv, verify=False, timeout=10)
        soup = BeautifulSoup(res_bcv.text, 'html.parser')
        dolar_div = soup.find('div', id='dolar')
        if dolar_div:
            texto_bcv = dolar_div.find('strong').text.strip().replace(',', '.')
            precio_bcv = float(texto_bcv)
    except Exception as e:
        print(f"Error consultando BCV: {e}")
        
    tasa_intervencion = round(precio_bcv * 1.005, 4) if precio_bcv else None

    return jsonify({
        "p2p": precio_p2p, 
        "bcv": precio_bcv,
        "tasa_intervencion": tasa_intervencion
    })

if __name__ == '__main__':
    app.run(port=5000)
