#!/usr/bin/env python3
"""Met à jour data/projets.json à partir d'un export JSON-lines de la base de la page Projet.

Usage : python3 tools/sync_from_db.py <fichier_export.jsonl>
Chaque ligne : {"id": ..., "data": {...}}. Les champs d'affichage (icone, banniere)
sont conservés depuis le fichier existant. Les projets absents de la base sont gardés.
"""
import json, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJETS = ROOT / 'data' / 'projets.json'
PREFIX = 'https://github.com/irrever/'

def lire_export(chemin):
    docs = {}
    for ligne in open(chemin, encoding='utf-8'):
        ligne = ligne.strip()
        if ligne.startswith('{'):
            o = json.loads(ligne)
            docs[o['id']] = o['data']
    return docs

def depots(valeur):
    noms = []
    for morceau in (valeur or '').split(','):
        m = morceau.strip().replace(PREFIX, '').strip('/')
        if m:
            noms.append(m)
    return noms

def main():
    if len(sys.argv) != 2:
        sys.exit('Usage : sync_from_db.py <export.jsonl>')
    docs = lire_export(sys.argv[1])
    if not docs:
        sys.exit('Export vide : rien n\'est modifié.')
    ancien = json.loads(PROJETS.read_text(encoding='utf-8'))
    sortie = []
    vus = set()
    for p in ancien:
        vus.add(p['id'])
        d = docs.get(p['id'])
        if d is None:
            sortie.append(p)
            continue
        nouveau = dict(p)
        nouveau.update({
            'nom': d.get('nom', p.get('nom', '')),
            'type': d.get('type', ''),
            'client': d.get('client', ''),
            'statut': d.get('statut', 'Idée'),
            'avancement': d.get('avancement', 0),
            'prochaine': d.get('prochaine', ''),
            'supabase': d.get('supabase', ''),
            'repos': depots(d.get('github', '')),
            'notes': d.get('notes', ''),
        })
        nouveau['journal'] = d.get('journal', [])
        if d.get('maintenance'):
            nouveau['maintenance'] = d['maintenance']
        else:
            nouveau.pop('maintenance', None)
        sortie.append(nouveau)
    for id_, d in docs.items():
        if id_ not in vus:
            print('Nouveau projet dans la base, ajouté sans icône :', id_)
            sortie.append({'id': id_, 'nom': d.get('nom', id_), 'icone': '', 'type': d.get('type', ''),
                           'client': d.get('client', ''), 'statut': d.get('statut', 'Idée'),
                           'avancement': d.get('avancement', 0), 'prochaine': d.get('prochaine', ''),
                           'supabase': d.get('supabase', ''), 'repos': depots(d.get('github', '')),
                           'notes': d.get('notes', '')})
    PROJETS.write_text(json.dumps(sortie, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('projets.json mis à jour :', len(sortie), 'projets')

if __name__ == '__main__':
    main()
