"""Atualiza as principais notícias de cada esporte (Google Notícias, em português).

Roda no GitHub Actions. Mantém as notícias atuais se a busca falhar.
"""
import json
import pathlib
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

ARQ = pathlib.Path(__file__).resolve().parent.parent / "data" / "esportes.json"


def buscar(q, n=5):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q + " when:7d", "hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (calendario-esportivo)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raiz = ET.fromstring(r.read())
    itens = []
    for it in raiz.iter("item"):
        titulo = it.findtext("title", "")
        fonte = it.findtext("source", "") or (titulo.rsplit(" - ", 1)[-1] if " - " in titulo else "")
        if fonte and titulo.endswith(" - " + fonte):
            titulo = titulo[: -len(" - " + fonte)]
        try:
            data = parsedate_to_datetime(it.findtext("pubDate", "")).strftime("%d/%m/%Y")
        except Exception:  # noqa: BLE001
            data = ""
        itens.append({"titulo": titulo.strip(), "fonte": fonte, "data": data, "url": it.findtext("link", "")})
        if len(itens) >= n:
            break
    return itens


def main():
    esportes = json.loads(ARQ.read_text(encoding="utf-8"))
    for s in esportes:
        try:
            novas = buscar(s.get("busca_noticias") or s["nome"])
            if len(novas) >= 2:
                s["noticias"] = novas
                print(s["id"], len(novas), "notícias")
        except Exception as ex:  # noqa: BLE001
            print(s["id"], "notícias mantidas:", ex)
    ARQ.write_text(json.dumps(esportes, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
