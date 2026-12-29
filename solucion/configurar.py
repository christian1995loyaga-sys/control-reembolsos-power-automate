"""Prepara la solución con tu sitio de SharePoint y tus correos, lista para importar.

Uso:
  python configurar.py --sitio https://TUEMPRESA.sharepoint.com/sites/TUSITIO \
      --jefe jefe@tuempresa.com --administracion admin@tuempresa.com \
      --colaborador pruebas@tuempresa.com
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

AQUI = Path(__file__).parent
SITIO = "https://contoso.sharepoint.com/sites/reembolsos"

p = argparse.ArgumentParser(description="Configura la solución de reembolsos")
p.add_argument("--sitio", required=True, help="Dirección del sitio de SharePoint")
p.add_argument("--jefe", required=True, help="Quien aprueba los reembolsos")
p.add_argument("--administracion", required=True, help="Quien coordina el pago")
p.add_argument("--colaborador", required=True, help="Recibe los avisos de los gastos de prueba")
a = p.parse_args()

salida = AQUI / "ReembolsosSharePoint-listo.zip"
with zipfile.ZipFile(AQUI / "ReembolsosSharePoint.zip") as origen, \
        zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as destino:
    for nombre in origen.namelist():
        texto = origen.read(nombre).decode("utf-8")
        if nombre.endswith(".json"):
            texto = texto.replace(SITIO, a.sitio.rstrip("/"))
            texto = texto.replace("jefe@example.com", a.jefe)
            texto = texto.replace("administracion@example.com", a.administracion)
            texto = re.sub(r"[\w.]+@example\.com", lambda _: a.colaborador, texto)
            json.loads(texto)
        destino.writestr(nombre, texto)
print("Creado:", salida.name)
