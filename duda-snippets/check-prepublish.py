#!/usr/bin/env python3
"""Revisión previa a publicar un post del blog de MLG.

Uso:  python3 duda-snippets/check-prepublish.py archivo1.html [archivo2.html ...]

Bloquea (código de salida 1) si el texto visible contiene:
  - "Needs verification" (citas sin verificar por un abogado)
  - corchetes de relleno, p. ej. "Linsao v. [Insurer]" o "[child's name]"
  - el número viejo (408) 963-7533 (el principal es (650) 383-1266)
  - "specializing", "specialist", "certified" o "expert" (reglas 7.1 a 7.4; solo con certificación de la State Bar)
Los corchetes de alteración en citas ("[e]vidence") y las notas al pie ("[1]") se marcan como AVISO
para que alguien los revise, pero no bloquean.
"""
import html, re, sys

def visible_text(raw):
    raw = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', raw)
    raw = re.sub(r'(?s)<!--.*?-->', ' ', raw)
    return html.unescape(re.sub(r'<[^>]+>', ' ', raw))

BLOCK = [
    ('Needs verification', re.compile(r'(?i)needs?\s+verification')),
    ('Número viejo 408', re.compile(r'408\D{0,3}963\D{0,3}7533')),
    ('Lenguaje de especialista (regla 7.4)', re.compile(r'(?i)\b(speciali[sz](?:ing|es|e|t|ts)|certified|experts?)\b')),
]
BRACKET = re.compile(r'\[([^\]\n]{1,60})\]')
QUOTE_ALT = re.compile(r'^(?:[a-zA-Z]|\d{1,2}|\.\.\.|…|\u2026\.?|sic)$')

def check(path):
    text = visible_text(open(path, encoding='utf-8').read())
    errors, warnings = [], []
    for label, rx in BLOCK:
        for m in rx.finditer(text):
            errors.append(f'{label}: ...{text[max(0, m.start()-50):m.end()+30].strip()}...')
    for m in BRACKET.finditer(text):
        ctx = f'...{text[max(0, m.start()-40):m.end()+20].strip()}...'
        (warnings if QUOTE_ALT.match(m.group(1).strip()) else errors).append(f'Corchetes: {ctx}')
    if not re.search(r'650\D{0,3}383\D{0,3}1266', text):
        warnings.append('No aparece el número principal (650) 383-1266')
    return errors, warnings

failed = False
for p in sys.argv[1:]:
    errs, warns = check(p)
    print(f'\n== {p}: {"NO PUBLICAR" if errs else "OK"}')
    for e in errs: print('  ERROR ', ' '.join(e.split()))
    for w in warns: print('  AVISO ', ' '.join(w.split()))
    failed |= bool(errs)
sys.exit(1 if failed else 0)
