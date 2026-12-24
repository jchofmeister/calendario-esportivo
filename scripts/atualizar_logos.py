"""Busca na API pública da ESPN os logos dos times e das ligas de futebol e grava em data/logos.json.
Uso editorial, pessoal e sem fins lucrativos: o site só aponta para as imagens da ESPN, não copia os arquivos.
Roda no GitHub Actions (chamado pelo build.py). Sem internet, não faz nada."""
import json, re, unicodedata, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LIGAS = {
    "premier-league": "eng.1", "la-liga": "esp.1", "serie-a": "ita.1", "bundesliga": "ger.1", "ligue-1": "fra.1",
    "champions": "uefa.champions", "brasileirao": "bra.1", "brasileirao-b": "bra.2", "libertadores": "conmebol.libertadores",
    "sul-americana": "conmebol.sudamericana", "copa-do-brasil": "bra.copa_do_brazil",
}
APELIDOS = {  # nome no site -> nome na ESPN
    "bayern de munique": "bayern munich", "inter de milao": "internazionale", "olympique de marselha": "marseille",
    "colonia": "fc cologne", "hamburgo": "hamburg sv", "atletico de madrid": "atletico madrid",
    "borussia m'gladbach": "borussia monchengladbach", "aek atenas": "aek athens", "slavia praga": "slavia prague",
    "paris saint-germain": "paris saint-germain", "milan": "ac milan", "roma": "as roma", "lyon": "lyon",
    "deportivo la coruna": "deportivo la coruna", "sporting": "sporting cp", "porto": "fc porto",
}

def norm(s):
    s = unicodedata.normalize("NFD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9' ]", " ", s).strip()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    p = DATA / "logos.json"
    logos = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"times": {}, "competicoes": {}}
    comps = json.loads((DATA / "competicoes.json").read_text(encoding="utf-8"))
    comps = comps["competicoes"] if isinstance(comps, dict) else comps
    mudou = 0
    for c in comps:
        liga = LIGAS.get(c["id"])
        if not liga:
            continue
        try:
            d = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{liga}/teams")
        except Exception as e:
            print("logos: falhou", liga, e); continue
        lg = d.get("sports", [{}])[0].get("leagues", [{}])[0]
        try:
            sb = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{liga}/scoreboard")
            ll = (sb.get("leagues") or [{}])[0].get("logos") or []
            if ll:
                logos["competicoes"][c["id"]] = ll[0]["href"]
        except Exception:
            pass
        idx = {}
        for t in lg.get("teams", []):
            t = t.get("team", t)
            href = (t.get("logos") or [{}])[0].get("href")
            if not href:
                continue
            for k in (t.get("displayName"), t.get("shortDisplayName"), t.get("name"), t.get("location"), t.get("nickname")):
                if k:
                    idx.setdefault(norm(k), href)
        for tm in c.get("times", []):
            n = norm(tm["nome"]); n2 = norm(re.sub(r"-[A-Z]{2}$", "", tm["nome"]))
            href = idx.get(APELIDOS.get(n, n)) or idx.get(n2) or next((v for k, v in idx.items() if n2 and (k.startswith(n2) or n2.startswith(k)) and len(k) > 3), None)
            if href:
                logos["times"]["futebol:" + tm["id"]] = href; mudou += 1
    p.write_text(json.dumps(logos, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"logos: {mudou} times de futebol")

if __name__ == "__main__":
    main()
