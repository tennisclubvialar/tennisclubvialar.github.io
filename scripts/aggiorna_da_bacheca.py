"""Copia nel sito i dati della bacheca: schermate e prezzi (bacheca-dati.js),
post Instagram, classifica e immagini/video delle locandine. Non cancella nulla."""
import shutil, sys, os, filecmp
src = sys.argv[1] if len(sys.argv) > 1 else 'bacheca'
dst = sys.argv[2] if len(sys.argv) > 2 else '.'
s = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
i = s.index('const BACHECA = {'); j = s.index('\n};', i) + 3
nuovo = s[i:j] + '\n'
p = os.path.join(dst, 'bacheca-dati.js')
vecchio = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
if nuovo != vecchio:
    open(p, 'w', encoding='utf-8').write(nuovo); print('aggiornato bacheca-dati.js')
def copia(rel):
    a = os.path.join(src, rel)
    if not os.path.isdir(a): return
    for root, _, files in os.walk(a):
        for f in files:
            sp = os.path.join(root, f); dp = os.path.join(dst, os.path.relpath(sp, src))
            if not os.path.exists(dp) or not filecmp.cmp(sp, dp, shallow=False):
                os.makedirs(os.path.dirname(dp), exist_ok=True); shutil.copy2(sp, dp); print('copiato', os.path.relpath(sp, src))
for d in ['instagram', 'classifica', 'assets/locandine', 'assets/video', 'assets/foto', 'assets/viaggi', 'assets/sponsor']:
    copia(d)

# filtro privacy: nomi dei soci e dei ragazzi abbreviati
import importlib.util as _u
_sp=_u.spec_from_file_location('privacy', os.path.join(os.path.dirname(os.path.abspath(__file__)),'privacy.py')); _m=_u.module_from_spec(_sp); _sp.loader.exec_module(_m); _m.applica(dst)
