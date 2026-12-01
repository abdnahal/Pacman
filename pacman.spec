# -*- mode: python ; coding: utf-8 -*-
# Runtime assets retain the layout used by pacman.display and pacman.game.
a = Analysis(
    ['pac-man.py'],
    pathex=[],
    binaries=[],
    datas=[('images', 'images'), ('sounds', 'sounds')],
    hiddenimports=['mazegenerator'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='pacman',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='pacman',
)
