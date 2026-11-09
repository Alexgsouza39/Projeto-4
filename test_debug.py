"""MIT License (c) 2025 Alex Guariroba de Souza — see LICENSE"""

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Debug script para capturar erros do main_tk.py"""

import sys
import traceback

try:
    print("Importando módulos...")
    import tkinter as tk
    print("✓ tkinter OK")
    from tkinter import ttk, messagebox, filedialog
    print("✓ tkinter submodules OK")
    from pathlib import Path
    print("✓ pathlib OK")
    from datetime import datetime
    print("✓ datetime OK")
    import pandas as pd
    print(f"✓ pandas {pd.__version__} OK")
    import re
    print("✓ re OK")
    
    print("\nCarregando main_tk.py...")
    import main_tk
    print("✓ main_tk.py carregado com sucesso!")
    
    print("\nCriando aplicação...")
    app = main_tk.App()
    print("✓ App() inicializado com sucesso!")
    
except Exception as e:
    print(f"\n❌ ERRO CAPTURADO:")
    print(f"   Tipo: {type(e).__name__}")
    print(f"   Mensagem: {e}")
    print("\nTraceback completo:")
    traceback.print_exc()
    sys.exit(1)

print("\n✅ Tudo funcionando normalmente!")

