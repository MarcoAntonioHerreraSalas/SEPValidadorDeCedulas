from flask import Flask, request, jsonify
import requests
import urllib3
import ssl
import os

# --- CONFIGURACIÓN DE SEGURIDAD (Tu código original) ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class SSLAdapter(requests.adapters.HTTPAdapter):
    """Adaptador que fuerza el uso de un cifrado compatible con servidores viejos."""
    def init_poolmanager(self, *args, **kwargs):
        context = ssl.create_default_context()
        # PRIMERO: Desactiva la validación del nombre de host
        context.check_hostname = False 
        # SEGUNDO: Cambia el modo de verificación a ninguno
        context.verify_mode = ssl.CERT_NONE 
        context.set_ciphers('DEFAULT@SECLEVEL=1')
        kwargs['ssl_context'] = context
        return super(SSLAdapter, self).init_poolmanager(*args, **kwargs)

# --- INICIALIZACIÓN DE FLASK ---
app = Flask(__name__)

def consultar_sep(payload):
    url = "https://cedulaprofesional.sep.gob.mx/api/solr/profesionista/consultar/byDetalle"
    # Nota: Los tokens de la SEP suelen expirar, asegúrate de mantenerlo actualizado
    token = os.environ.get("SEP_TOKEN")
    print(f"Usando token: {token[:10]}...")  # Solo muestra los primeros caracteres para seguridad

    
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Origin": "https://cedulaprofesional.sep.gob.mx",
        "Referer": "https://cedulaprofesional.sep.gob.mx"
    }

    session = requests.Session()
    session.mount("https://", SSLAdapter())

    try:
        response = session.post(url, headers=headers, json=payload, verify=False, timeout=15)
        if response.status_code == 200: 
            res_json = response.json()
            if isinstance(res_json, list) and len(res_json) > 0:
                return True
            else:
                return False
        else:
            print(f"Error: {response.status_code}: {response.json()}")
            return False
    except Exception as e:
        print(f"Error: {response.status_code}: {response.text}")
        return False

# --- ENDPOINT API ---
@app.route('/validar-profesionista', methods=['POST'])
def validar():
    data = request.get_json()

    existe = consultar_sep(data)
    
    return jsonify({"profesionistaExiste": existe})

if __name__ == '__main__':
    app.run(debug=True, port=5000)