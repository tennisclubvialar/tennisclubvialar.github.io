"""Filtro privacy del sito: abbrevia i nomi dei soci e dei ragazzi.
- Nelle notizie della bacheca "Valerio De Sanctis" diventa "Valerio D.S.".
- Nella classifica e nei tornei "De Sanctis V." diventa "D.S. V.", "Vincenzoni" diventa "V.".
- I nomi dello staff restano completi (sono la presentazione pubblica del circolo).
Si applica ai file del sito, mai alla bacheca."""
import json, re, os, sys

NOMI = set('''Alessandro Alessio Alberto Andrea Angelo Antonio Arianna Aurora Beatrice Benedetta Bianca Camilla Carlo Carlotta Caterina Cecilia Chiara
Claudio Cristian Cristiano Daniele Davide Diego Edoardo Elena Eleonora Elisa Emanuele Emma Enrico Federica Federico Filippo Francesca Francesco Gabriele
Gaia Giacomo Gianluca Gianmarco Giada Giorgia Giorgio Giovanni Giulia Giulio Giuseppe Greta Guido Ginevra Irene Jacopo Leonardo Lorenzo Luca Lucia Ludovica
Luigi Manuel Marco Margherita Maria Mario Martina Massimo Matilde Matteo Mattia Maurizio Michela Michele Mirko Nicola Nicolò Niccolò Noemi Paola Paolo
Pietro Raffaele Riccardo Roberta Roberto Rebecca Sara Samuele Sergio Simone Sofia Stefano Tommaso Valentina Valerio Vittoria Vittorio Viola Fabio
Fabrizio Flavio Franco Gabriella Gianni Ilaria Laura Livia Marta Monica Nina Ottavio Pierluigi Renato Rita Silvia Simona Ugo Alice Agnese Adele
Anna Angela Cristina Daniela Diana Dario Elio Ettore Fulvio Gaetano Ivan Leo Lucio Marcello Marina Mauro Nadia Nicolas Orlando Patrizia Piero Rocco
Salvatore Sandro Tiziana Tiziano Umberto Valeria Vincenzo Walter Zoe Christian Thomas Kevin Samuel Mattias Achille Brando Cesare Dante Enea Ettore'''.split())
PART = r"(?:(?:De|Di|Del|Della|Dello|Dal|Da|La|Lo|Li|Le|D'|De')\s?)?"
COGN = r"[A-Z][a-zà-ùA-Z'’]+"

def sigla_cognome(c):
    parti = re.split(r"[\s'’]+", c.strip())
    return ''.join(p[0].upper() + '.' for p in parti if p)

def nome_corto(nome_completo):
    """'Valerio De Sanctis' -> 'Valerio D.S.' ; 'Tommaso Maria Salvatori' -> 'Tommaso M. S.'"""
    t = nome_completo.split()
    return t[0] + ' ' + sigla_cognome(' '.join(t[1:]))

def classifica_nome(n):
    """'De Sanctis V.' -> 'D.S. V.' ; 'Vincenzoni' -> 'V.' ; 'Conte MA.' -> 'C. MA.'"""
    n = n.strip()
    if re.fullmatch(r"[A-Z.\s]+", n): return n
    m = re.match(r"^(.*?)\s+([A-Z]{1,3}\.)$", n)
    if m: return sigla_cognome(m.group(1)) + ' ' + m.group(2)
    if re.fullmatch(r"(?:[A-Z]\.\s?)+", n): return n
    return sigla_cognome(n)

# Professionisti e staff del circolo: restano con nome e cognome completi
PROFESSIONISTI = {"Luca Merli", "Flavio Andreozzi", "Luca Mengozzi", "Danilo Monsone", "Mario Paura", "Lorenzo Vincenti",
                  "Fabio Meringolo", "Gianmarco Meringolo", "Francesca Dell'Osa"}
def staff(testo):
    return set(re.findall(r'nome:\s*"([^"]+)"', testo)) | PROFESSIONISTI

def testo_notizie(s, esenti):
    pat = re.compile(r"\b(" + "|".join(sorted(NOMI, key=len, reverse=True)) + r")((?:\s(?:" + "|".join(NOMI) + r"))?)\s(" + PART + COGN + r"(?:\s" + COGN + r")?)")
    def sub(m):
        full = m.group(0)
        if any(full.startswith(x) or x.startswith(full) for x in esenti): return full
        cg = m.group(3)
        if cg.split()[0] in NOMI and len(cg.split()) == 1: return full
        return m.group(1) + (' ' + m.group(2).strip()[0] + '.' if m.group(2) else '') + ' ' + sigla_cognome(cg)
    out = pat.sub(sub, s)
    return re.sub(r'(\b[A-Z]\.)\.(?=[\s"!?,]|$)', r'\1', out)

WA_COMMUNITY = "https://wa.me/393926218466?text=" + "Ciao!%20Sono%20socio%2Fa%20e%20vorrei%20entrare%20nella%20community%20WhatsApp%20del%20circolo."
def community(s):
    """Il link d'invito al gruppo WhatsApp non va pubblicato: si chiede l'accesso alla segreteria."""
    s = re.sub(r"https://chat\.whatsapp\.com/[A-Za-z0-9]+", WA_COMMUNITY, s)
    return re.sub(r'\s*qr:\s*"assets/qr/whatsapp-gruppo\.png",[^\n]*', '', s)

def applica(root='.'):
    p = os.path.join(root, 'bacheca-dati.js')
    if os.path.exists(p):
        s = open(p, encoding='utf-8').read(); n = community(testo_notizie(s, staff(s)))
        if n != s: open(p, 'w', encoding='utf-8').write(n); print('privacy: nomi abbreviati in bacheca-dati.js')
    mappa = {}
    p = os.path.join(root, 'classifica', 'classifica.json')
    if os.path.exists(p):
        c = json.load(open(p, encoding='utf-8'))
        for cat in c.get('categorie', []):
            for g in cat.get('giocatori', []):
                v = classifica_nome(g['nome']); mappa[g['nome']] = v; g['nome'] = v
        json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = os.path.join(root, 'tornei.json')
    if os.path.exists(p):
        t = json.load(open(p, encoding='utf-8'))
        for r in t.get('rodei', []):
            for k in ('vincitore', 'finalista', 'consolazione'):
                if r.get(k): v = classifica_nome(r[k]); mappa[r[k]] = v; r[k] = v
        json.dump(t, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    for f in ('tornei.html', 'index.html'):
        p = os.path.join(root, f)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read(); o = s; s = community(s)
        for a, b in sorted(mappa.items(), key=lambda x: -len(x[0])):
            if a != b: s = re.sub(r'(?<=[>\s])' + re.escape(a) + r'(?=[<\s.,])', b, s)
        if s != o: open(p, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    applica(sys.argv[1] if len(sys.argv) > 1 else '.')
