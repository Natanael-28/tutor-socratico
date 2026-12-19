"""Configuración común de las pruebas.

La clave de API se define antes de importar la aplicación porque `app.config`
la valida en el momento de la importación y aborta si falta. Las pruebas no
llegan a la red: la única función que llamaría a Gemini se sustituye en cada
caso que la necesita.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("GEMINI_API_KEY", "clave_ficticia_para_pruebas")

# Permitir importar el paquete `app` sin instalarlo
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
