from flask import Flask, request, jsonify
import requests
import urllib3
import ssl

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
    token = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJMdTM5Nk43RGVHS1Y2RnYwM0pDY0RqVXMwak94ZHVVMWxESTd2X3BYamVnIn0.eyJleHAiOjE4MDMyMzQwMDEsImlhdCI6MTc3MTY5ODAwMSwianRpIjoiN2VmNTk1NjgtMWYzYy00NjFhLTk1ZDMtYzYzZTBiYmNjZDRlIiwiaXNzIjoiaHR0cHM6Ly9kZ3RpY2tleWNsb2FrLnNlcC5nb2IubXgvcmVhbG1zL3JucCIsImF1ZCI6ImFjY291bnQiLCJzdWIiOiI1MzI4YjRjYi04YTM2LTQ4YTgtODIzMi1jNTg4NTQ2ZGY4OTYiLCJ0eXAiOiJCZWFyZXIiLCJhenAiOiJybnAtYW5ndWxhci1hcHAtcHJvZCIsImFjciI6IjEiLCJhbGxvd2VkLW9yaWdpbnMiOlsiaHR0cHM6Ly9jZWR1bGFwcm9mZXNpb25hbC5zZXAuZ29iLm14Il0sInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJkZWZhdWx0LXJvbGVzLXJucCIsIm9mZmxpbmVfYWNjZXNzIiwidW1hX2F1dGhvcml6YXRpb24iXX0sInJlc291cmNlX2FjY2VzcyI6eyJhY2NvdW50Ijp7InJvbGVzIjpbIm1hbmFnZS1hY2NvdW50IiwibWFuYWdlLWFjY291bnQtbGlua3MiLCJ2aWV3LXByb2ZpbGUiXX19LCJzY29wZSI6InByb2ZpbGUgZW1haWwgREdUSUNfQVBQTElDQVRJT04iLCJjbGllbnRIb3N0IjoiMTY4LjI1NS4xMDEuNDkiLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsInByZWZlcnJlZF91c2VybmFtZSI6InNlcnZpY2UtYWNjb3VudC1ybnAtYW5ndWxhci1hcHAtcHJvZCIsImNsaWVudEFkZHJlc3MiOiIxNjguMjU1LjEwMS40OSIsImNsaWVudF9pZCI6InJucC1hbmd1bGFyLWFwcC1wcm9kIn0.gz6rT2u4q8jWMKeZlFxbBWJ4nrnzUGIXe0G8YBRCU741A9p7VTIdNXF_t8zU5sQzWyn1seUEQPsCNbHSg3MFBJJi4bHFZoYDShEwIHgSAcbb3UrkHMcQ1H2ehnYkZdYeLqOn-Rq5dH6w9JQMnyRckgyF1XqLWaFivnwNEEH07XYfksDOmvghR0t4NaTlcGCXtKJrXXZiN66LHHY54R91f-_9jDx2vXPplttTWa2VoUByyGOGhPjbpk9Jb0MKAgtI71cMX3FQBzi-WvXtWBINfeVpZkD68cyoOyufA61zKJfvr37128jMCx-H94zkdgOfMVWx9O6vxtW-2TWUsNV4Hg"

    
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