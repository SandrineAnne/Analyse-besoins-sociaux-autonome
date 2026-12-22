"""Accès réseau avec cache disque et nouvelles tentatives.

Toutes les sources sont publiques et sans clé. Le cache évite de réinterroger les
serveurs : une ABS refaite le lendemain repart des fichiers déjà téléchargés.
"""
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request

CACHE = os.environ.get('ABS_CACHE', os.path.join(os.path.expanduser('~'), '.cache', 'abs-kit'))
AGENT = 'abs-kit/1.0 (analyse des besoins sociaux ; donnees publiques)'


class ErreurSource(Exception):
    """Une source n'a pas répondu ou a répondu de façon inattendue."""


def _chemin(cle, ext):
    os.makedirs(CACHE, exist_ok=True)
    return os.path.join(CACHE, hashlib.sha256(cle.encode('utf-8')).hexdigest()[:32] + ext)


def url_avec(url, params=None):
    if not params:
        return url
    return url + ('&' if '?' in url else '?') + urllib.parse.urlencode(params, doseq=True)


def lire(url, params=None, binaire=False, essais=4, delai=60, duree_cache_h=24 * 30):
    """Renvoie le texte (ou les octets) d'une URL, en passant par le cache."""
    complet = url_avec(url, params)
    fichier = _chemin(complet, '.bin' if binaire else '.txt')
    if os.path.exists(fichier) and (time.time() - os.path.getmtime(fichier)) < duree_cache_h * 3600:
        with open(fichier, 'rb') as f:
            data = f.read()
        return data if binaire else data.decode('utf-8')
    derniere = None
    for n in range(essais):
        try:
            req = urllib.request.Request(complet, headers={'User-Agent': AGENT, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=delai) as r:
                data = r.read()
            with open(fichier, 'wb') as f:
                f.write(data)
            return data if binaire else data.decode('utf-8')
        except Exception as e:  # réseau, 429, 5xx…
            derniere = e
            time.sleep(1.5 * (n + 1))
    raise ErreurSource('%s : %s' % (complet[:160], derniere))


def lire_json(url, params=None, **k):
    return json.loads(lire(url, params, **k))
