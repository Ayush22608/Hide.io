# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# ------------------------------------------------------------------
# CHANGE THIS LINE ONLY:
# For non-obfuscated build:
entry_script = "main.py"
# For PyArmor-obfuscated build:
entry_script = os.path.join("obf_src", "main.py")
# ------------------------------------------------------------------

# ---- AUTO COLLECT SUBMODULES ----

# automatically collect ALL PyQt5 submodules
pyqt_mods = collect_submodules("PyQt5")
json_mods = collect_submodules("json")
requests_mods = collect_submodules("requests")
cryptography_mods = collect_submodules("cryptography")
hashlib_modds = collect_submodules("hashlib")
uuid_mods = collect_submodules("uuid")

# collect your OWN modules (change "src" to project folder)
# if your Python files live in current directory, set to "."

hidden_imports = pyqt_mods + json_mods + requests_mods + cryptography_mods + hashlib_modds + uuid_mods

# ---- DATA FILES ----
datas = [
    ("ca.crt", "."),  # bundle cert file next to EXE
]

datas += [(root, root) for root, _, _ in os.walk(".") if os.path.basename(os.path.split(root)[0]) not in ("build", "dist", "__pycache__", "obf_src") and "__pycache__" not in root]


a = Analysis(
    [entry_script],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=False,
    name='HideIO',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='HideIO',
)
