"""Ajoute (ou met à jour) un bilan du dimanche dans ce dépôt.

Usage, depuis la racine du dépôt :
    python3 outils/publier.py chemin/vers/semaine.json

Le JSON de la semaine a le format de l'infographie (voir README.md et semaines/*.json).
Le script :
  1. remplit modele.html avec ces données -> semaines/AAAA-MM-JJ-sNN.html
  2. copie les données                     -> semaines/AAAA-MM-JJ-sNN.json
  3. met à jour index.json et index.html (la liste de tous les bilans)
Il n'a besoin que de Python 3, sans rien installer.
"""
import json, re, sys, html, pathlib

RACINE = pathlib.Path(__file__).resolve().parent.parent
MOIS = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']


def date_courte(iso):
    a, m, j = iso.split('-')
    return f"{int(j)} {MOIS[int(m) - 1]}"


def gras(t):
    t = html.escape(t or '')
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)


def sans_gras(t):
    return re.sub(r'\*\*(.+?)\*\*', r'\1', t or '')


def publier(chemin):
    data = json.loads(pathlib.Path(chemin).read_text(encoding='utf-8'))
    for cle in ('semaine', 'du', 'au'):
        if cle not in data:
            sys.exit(f"Il manque « {cle} » dans {chemin}")
    nom = f"{data['du']}-s{int(data['semaine']):02d}"
    (RACINE / 'semaines').mkdir(exist_ok=True)

    tpl = (RACINE / 'modele.html').read_text(encoding='utf-8')
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')
    page, n = re.subn(r'(<script type="application/json" id="bilan">)(.*?)(</script>)',
                      lambda m: m.group(1) + '\n' + blob + '\n' + m.group(3), tpl, count=1, flags=re.S)
    if n != 1:
        sys.exit("Le bloc de données est introuvable dans modele.html")
    titre = f"Bilan S{data['semaine']} · {date_courte(data['du'])}"
    page = re.sub(r'<title>.*?</title>', f'<title>{html.escape(titre)}</title>', page, count=1)
    (RACINE / 'semaines' / f'{nom}.html').write_text(page, encoding='utf-8')
    (RACINE / 'semaines' / f'{nom}.json').write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    idx_path = RACINE / 'index.json'
    idx = json.loads(idx_path.read_text(encoding='utf-8')) if idx_path.exists() else []
    idx = [e for e in idx if e.get('du') != data['du']]
    lev = data.get('levier') or {}
    idx.append({
        'semaine': data['semaine'], 'du': data['du'], 'au': data['au'], 'fait_le': data.get('fait_le'),
        'verdict': data.get('verdict'), 'phrase': sans_gras(data.get('phrase')),
        'levier': lev.get('titre'), 'defi': data.get('defi'),
        'decisions': [d.get('texte') if isinstance(d, dict) else d for d in data.get('decisions', [])],
        'page': f'semaines/{nom}.html', 'donnees': f'semaines/{nom}.json',
    })
    idx.sort(key=lambda e: e['du'])
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    ecrire_index(idx)
    print(f"Bilan S{data['semaine']} publié : semaines/{nom}.html ({len(idx)} bilan(s) au total)")


def ecrire_index(idx):
    couleur = {'DANS LES TEMPS': 'up', 'TROP VITE': 'warn', 'EN RETARD': 'dn'}
    cartes = []
    for e in reversed(idx):
        v = e.get('verdict') or ''
        cartes.append(f'''<a class="card" href="{html.escape(e['page'])}">
<div class="h"><span class="s">Semaine {e['semaine']}</span><span class="v {couleur.get(v, 'mu')}">{html.escape(v.capitalize())}</span></div>
<h2>{date_courte(e['du'])} au {date_courte(e['au'])}</h2>
<p>{html.escape(e.get('phrase') or '')}</p>
<dl>{f"<dt>Levier</dt><dd>{html.escape(e['levier'])}</dd>" if e.get('levier') else ''}{f"<dt>Défi</dt><dd>{html.escape(e['defi'])}</dd>" if e.get('defi') else ''}</dl>
<span class="go">Lire le bilan →</span></a>''')
    page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mes bilans du dimanche</title>
<meta name="claude:search" content="La liste des bilans du dimanche de Tempo, une carte par semaine de musculation, du plus récent au plus ancien. Chaque carte donne la trajectoire, la phrase du coach, le levier et le défi, et ouvre le bilan complet en infographie.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@200..700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f2f2f3,#09090b);--card:light-dark(#fff,#141417);--ink:light-dark(#0c0c0e,#f4f4f5);--ink2:light-dark(#3c3c43,#c9c9cf);--mut:light-dark(#76767e,#8b8b93);--line:light-dark(#0c0c0e14,#ffffff14);--good:light-dark(#178a5c,#3ecf8e);--bad:light-dark(#cf3b3b,#ff6b6b);--warn:light-dark(#b7791f,#f2c46b)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Geist,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:760px;margin:0 auto;padding:max(20px,env(safe-area-inset-top)) 14px 40px;display:grid;gap:14px}}
header{{background:#0b0b0d;color:#f4f4f5;border-radius:28px;padding:clamp(24px,5vw,40px)}}
header h1{{margin:0;font-size:clamp(32px,7vw,48px);line-height:1.05;font-weight:250;letter-spacing:-.04em}}header h1 b{{font-weight:700}}
header p{{margin:12px 0 0;color:#b4b4bb;max-width:52ch}}
.card{{display:block;background:var(--card);border-radius:24px;padding:clamp(20px,4vw,28px);color:inherit;text-decoration:none;box-shadow:0 1px 2px #0000000d}}
.card:focus-visible{{outline:2px solid var(--ink);outline-offset:3px}}
.h{{display:flex;justify-content:space-between;gap:10px;font-size:14px}}.s{{color:var(--mut)}}.v{{font-weight:600}}
h2{{margin:6px 0 8px;font-size:clamp(24px,5vw,30px);font-weight:250;letter-spacing:-.04em;line-height:1.1}}
p{{margin:0;color:var(--ink2)}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:14px 0 0;padding-top:14px;border-top:1px solid var(--line);font-size:15px}}dt{{color:var(--mut)}}dd{{margin:0}}
.go{{display:inline-block;margin-top:14px;font-weight:600}}
.up{{color:var(--good)}}.dn{{color:var(--bad)}}.warn{{color:var(--warn)}}.mu{{color:var(--mut)}}
footer{{color:var(--mut);font-size:13px;text-align:center;padding-top:6px}}footer a{{color:inherit}}
</style>
</head>
<body>
<main class="wrap">
<header><h1>Mes bilans <b>du dimanche</b></h1><p>Une semaine de muscu par carte, jusqu'à la photo 2 du 1er juin 2027. Gardés ici, en dehors de Claude.</p></header>
{chr(10).join(cartes)}
<footer>{len(idx)} bilan(s) · <a href="https://durdos.github.io/Tempo/">Ouvrir Tempo</a> · <a href="index.json">données</a></footer>
</main>
</body>
</html>
'''
    (RACINE / 'index.html').write_text(page, encoding='utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    publier(sys.argv[1])
