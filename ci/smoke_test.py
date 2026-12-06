import json
import os
import sys
import time
import urllib.error
import urllib.request

URL = os.environ.get("APP_URL", "http://localhost:5000")


def pedir(metodo, ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(URL + ruta, data=datos, method=metodo,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def esperar_app(segundos=90):
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            if pedir("GET", "/api/noticias")[0] == 200:
                return
        except OSError:
            pass
        time.sleep(2)
    sys.exit("La app no respondio a tiempo")


def comprobar(condicion, mensaje):
    if not condicion:
        sys.exit("FALLO: " + mensaje)
    print("OK:", mensaje)


esperar_app()

estado, html = pedir("GET", "/")
comprobar(estado == 200 and "<html" in html.lower(), "la pagina principal carga")

estado, cuerpo = pedir("GET", "/api/noticias")
noticias = json.loads(cuerpo)
comprobar(estado == 200 and len(noticias) >= 7, f"la API lista {len(noticias)} noticias")

usuario = f"ci_{int(time.time())}"
estado, _ = pedir("POST", "/api/usuarios",
                  {"nombre_completo": "Usuario CI", "nombre_usuario": usuario})
comprobar(estado == 201, "la API crea un usuario en la base de datos")

estado, _ = pedir("POST", "/api/usuarios",
                  {"nombre_completo": "Usuario CI", "nombre_usuario": usuario})
comprobar(estado == 409, "la API rechaza un usuario repetido")

print("Todas las pruebas pasaron")
