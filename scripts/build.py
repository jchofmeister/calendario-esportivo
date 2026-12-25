"""Gera os arquivos .ics e o index.html do site a partir de data/.

Uso: python scripts/build.py [--base-url https://usuario.github.io/calendario-esportivo/]
A URL base é usada nos botões de assinatura (Google/Outlook/Apple). Também pode vir
da variável de ambiente BASE_URL ou do arquivo config.json.
"""
import json
import re, os, pathlib, re, sys, unicodedata
from datetime import datetime, timezone, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT_ICS = ROOT / "ics"
def logos_para_saida():
    """Logos do site. Na versão do artifact usa arquivos locais; tira os que ainda não têm arquivo."""
    if not (DATA / "logos.json").exists():
        return {}
    lg = json.loads((DATA / "logos.json").read_text(encoding="utf-8"))
    art = os.environ.get("ARTIFACT")
    if not art:
        return lg
    import re
    pasta = pathlib.Path(art).parent / "logos"
    def local(u):
        if "/i/" in u:
            return "logos/" + u.split("/i/")[1].replace("/", "_").replace(".png", ".webp")
        return "logos/wm_" + re.sub(r"[^A-Za-z0-9]", "_", u.split("/")[-1]) + ".webp"
    for grupo, m in lg.items():
        if isinstance(m, dict):
            lg[grupo] = {k: u for k, u in m.items() if not isinstance(u, str) or (pasta.parent / local(u)).exists()}
    return lg


PRESETS_BOLA = [
    ("", "Tudo", {"jogo", "playoff", "evento"}),
    ("-playoffs", "Só playoffs e finais", {"playoff"}),
]
PRESETS = [
    ("", "Tudo", {"treino", "classificacao", "sprint", "corrida"}),
    ("-sem-treinos", "Sem treinos", {"classificacao", "sprint", "corrida"}),
    ("-corridas", "Corridas + sprints", {"sprint", "corrida"}),
    ("-principal", "Só a corrida principal", {"corrida"}),
]


NICHO_MOTOR_OFF = {"nascar-brasil", "f1-academy", "f4-brasil"}



def posicoes(c):
    """Posição de cada time na classificação: {id: {p, g, r, n}} (posição, grupo, campanha, tamanho do grupo)."""
    if not c.get("times") or not c.get("tabelas"):
        return {}
    por_nome = {t["nome"]: t["id"] for t in c["times"]}
    out = {}
    for tab in c["tabelas"]:
        cols = tab["colunas"]
        tit = tab["titulo"]
        if c["id"] == "nba":
            g = "Leste" if "Leste" in tit else "Oeste"
            for r in tab["linhas"]:
                m = re.match(r"(\d+)\.\s*(.+)", r[0])
                if m and m.group(2) in por_nome:
                    out[por_nome[m.group(2)]] = {"p": int(m.group(1)), "g": g, "r": f"{r[1]}-{r[2]}", "n": len(tab["linhas"])}
        elif c["id"] == "nfl":
            conf = "AFC" if "AFC" in tit else "NFC"
            cont = {}
            for r in tab["linhas"]:
                cont[r[0]] = cont.get(r[0], 0) + 1
                if r[1] in por_nome:
                    out[por_nome[r[1]]] = {"p": cont[r[0]], "g": f"{conf} {r[0]}", "r": r[2], "n": 4}
        elif "#" in cols and "Pts" in cols:
            ip, it, ipts = cols.index("#"), cols.index("Time"), cols.index("Pts")
            for r in tab["linhas"]:
                if r[it] in por_nome:
                    out[por_nome[r[it]]] = {"p": int(r[ip]), "g": "", "r": f"{r[ipts]} pts", "n": len(tab["linhas"])}
    return out


def destaque(e, c):
    """Marca eventos de 1º escalão para o filtro 'Só destaques'."""
    t = e["tipo"]
    if t == "treino":
        return False
    if c["tipo"] == "motor":
        if c["id"] in NICHO_MOTOR_OFF:
            return False
        return t in ("corrida", "sprint") or (t == "classificacao" and c["id"] in ("f1", "motogp"))
    if c["id"] == "nba" and t == "jogo":
        redes = [r.strip() for r in e.get("obs", "").replace("TV nos EUA:", "").split(",")]
        return e["inicio"][5:10] == "12-25" or any(r in ("ABC", "ESPN", "NBC", "Prime Video") for r in redes)
    if c["id"] == "copa-do-brasil" and ("1ª fase" in e.get("evento", "") or e.get("sessao") == "1ª fase"):
        return False
    if c.get("grandes") and t == "jogo":
        return all(x in c["grandes"] for x in e.get("times", []))
    if c["popularidade"] == "nicho":
        return t == "playoff"
    return True


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not parts else 74):
            parts.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    parts.append(cur.decode("utf-8"))
    return "\r\n ".join(parts)


def ics_dt(iso):
    return iso.replace("-", "").replace(":", "")


def montar_ics(nome_cal, eventos, comps):
    agora = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    linhas = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Calendario Esportivo//PT-BR",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        f"X-WR-CALNAME:{esc(nome_cal)}", "X-WR-TIMEZONE:America/Sao_Paulo",
        "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H",
    ]
    for e in eventos:
        c = comps[e["competicao"]]
        titulo = f"{c['sigla']} {e['sessao']} – {e['evento']}"
        desc = [f"{e['evento']} – {c['nome']}." if c["tipo"] != "motor" else f"Etapa {e['etapa']} – {c['nome']} 2027."]
        if e.get("obs"):
            desc.append(e["obs"])
        if e.get("dia_inteiro"):
            desc.append("Horário ainda não divulgado: o evento marca o dia.")
        elif e.get("horario_estimado"):
            desc.append("Horário ESTIMADO: confirme na programação oficial da etapa.")
        else:
            desc.append("Horário oficial.")
        desc.append("Onde assistir: " + "; ".join(e.get("tv") or c["onde_assistir"]) + ".")
        uid = (e.get("uid") or f"{e['competicao']}-2027-{e['etapa']:02d}-{slug(e['sessao'])}") + "@calendario-esportivo"
        linhas += [
            "BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{agora}",
            *( [f"DTSTART;VALUE=DATE:{e['inicio'].replace('-', '')}", f"DTEND;VALUE=DATE:{e['fim'].replace('-', '')}"]
               if e.get("dia_inteiro") else [f"DTSTART:{ics_dt(e['inicio'])}", f"DTEND:{ics_dt(e['fim'])}"] ),
            f"SUMMARY:{esc(titulo)}", f"LOCATION:{esc(e['local'])}",
            f"DESCRIPTION:{esc(chr(10).join(desc))}",
            f"CATEGORIES:{esc(c['nome'])}",
            "STATUS:" + ("TENTATIVE" if e.get("horario_estimado") else "CONFIRMED"),
            "TRANSP:TRANSPARENT", "END:VEVENT",
        ]
    linhas.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in linhas) + "\r\n"


def tv_brasil(eventos):
    """Canal no Brasil por jogo (data/tv_brasil.json). Data no 'dia esportivo' de Brasília."""
    p = DATA / "tv_brasil.json"
    if not p.exists():
        return
    lista = json.loads(p.read_text(encoding="utf-8")).get("nba", [])
    mapa = {}
    for d, a, b, canal in lista:
        mapa[(d, frozenset([a, b]))] = canal
    def dia(e, delta=0):
        t = datetime.fromisoformat(e["inicio"].replace("Z", "+00:00")) - timedelta(hours=9) + timedelta(days=delta)
        return t.strftime("%d/%m")
    for e in eventos:
        if e["competicao"] != "nba":
            continue
        if "TV nos EUA" in (e.get("obs") or ""):
            e.pop("obs", None)
        ev = e.get("evento", "")
        if "play-in" in ev:
            e["tv"] = ["Prime Video", "NBA League Pass"]
        elif e["tipo"] == "playoff" and "Final da temporada" in ev:
            e["tv"] = ["ESPN e Disney+", "NBA League Pass"]
        elif len(e.get("times", [])) == 2:
            k = frozenset(e["times"])
            canal = mapa.get((dia(e), k)) or mapa.get((dia(e, -1), k)) or mapa.get((dia(e, 1), k))
            e["tv"] = [canal, "NBA League Pass"] if canal else ["NBA League Pass"]
    mapa_nfl = {}
    for d, a, b, canal in json.loads(p.read_text(encoding="utf-8")).get("nfl", []):
        mapa_nfl[(d, frozenset([a, b]))] = canal
    for e in eventos:
        if e["competicao"] != "nfl" or len(e.get("times", [])) != 2:
            continue
        k = frozenset(e["times"])
        canal = mapa_nfl.get((dia(e), k)) or mapa_nfl.get((dia(e, -1), k))
        if canal:
            e["tv"] = [canal] if "Netflix" in canal else [canal, "NFL Game Pass (DAZN)"]
            e.pop("obs", None)


def main():
    import os
    if os.environ.get("GITHUB_ACTIONS"):
        try:
            import atualizar_logos
            atualizar_logos.main()
        except Exception as e:
            print("logos: não atualizado", e)
    base = os.environ.get("BASE_URL", "")
    if "--base-url" in sys.argv:
        base = sys.argv[sys.argv.index("--base-url") + 1]
    cfg = ROOT / "config.json"
    if not base and cfg.exists():
        base = json.loads(cfg.read_text(encoding="utf-8")).get("base_url", "")
    if base and not base.endswith("/"):
        base += "/"

    comps_lista = json.loads((DATA / "competicoes.json").read_text(encoding="utf-8"))
    comps = {c["id"]: c for c in comps_lista}
    eventos = []
    for c in comps_lista:
        f = DATA / "eventos" / f"{c['id']}.json"
        if f.exists():
            eventos += json.loads(f.read_text(encoding="utf-8"))
    eventos.sort(key=lambda e: e["inicio"])
    tv_brasil(eventos)
    grandes_p = DATA / "grandes.json"
    for g in (json.loads(grandes_p.read_text(encoding="utf-8")) if grandes_p.exists() else []):
        a, _, sb = g["busca"].partition("|")
        for e in eventos:
            if e["competicao"] != g["competicao"] or e.get("grande"):
                continue
            txt = e.get("sessao", "") + " " + e.get("evento", "")
            if (sb and a in e.get("evento", "") and sb in e.get("sessao", "")) or (not sb and a in txt):
                e["grande"] = g["titulo"]
                break
        else:
            print("  grande evento não encontrado:", g["titulo"])

    OUT_ICS.mkdir(exist_ok=True)
    for velho in OUT_ICS.glob("*.ics"):
        velho.unlink()
    feeds, opcoes = {}, {}
    for c in comps_lista:
        evs = [e for e in eventos if e["competicao"] == c["id"]]
        vistos = set()
        opcoes[c["id"]] = []
        for sufixo, rotulo, tipos in (PRESETS if c["tipo"] == "motor" else PRESETS_BOLA):
            lista = [e for e in evs if e["tipo"] in tipos]
            assin = tuple(id(e) for e in lista)
            if not lista or assin in vistos:
                continue
            vistos.add(assin)
            chave = f"{c['id']}{sufixo}"
            nome_arq = f"{chave}.ics"
            texto = montar_ics(f"{c['sigla']} 2027" + (f" ({rotulo.lower()})" if sufixo else ""), lista, comps)
            (OUT_ICS / nome_arq).write_text(texto, encoding="utf-8", newline="")
            feeds[chave] = {"arquivo": f"ics/{nome_arq}", "eventos": len(lista), "rotulo": rotulo, "nome": f"{c['sigla']} 2027" + (f" ({rotulo.lower()})" if sufixo else ""), "comp": c["id"], "tipos": sorted(tipos)}
            opcoes[c["id"]].append(chave)
    times_feed = {}
    for c in comps_lista:
        if not c.get("times"):
            continue
        evs = [e for e in eventos if e["competicao"] == c["id"]]
        times_feed[c["id"]] = []
        for t in c["times"]:
            lista = [e for e in evs if t["id"] in e.get("times", []) or (e["tipo"] == "playoff" and not e.get("times"))]
            chave = f"{c['id']}-{t['id'].lower()}"
            texto = montar_ics(f"{c['sigla']} 2027 – {t['nome']}", lista, comps)
            (OUT_ICS / f"{chave}.ics").write_text(texto, encoding="utf-8", newline="")
            feeds[chave] = {"arquivo": f"ics/{chave}.ics", "eventos": len(lista), "rotulo": t["nome"], "nome": f"{c['sigla']} 2027 – {t['nome']}", "comp": c["id"], "time": t["id"]}
            times_feed[c["id"]].append(chave)
    # times que jogam mais de uma competição: um feed único por time
    times_unidos, grupos_t = {}, {}
    for c in comps_lista:
        for t in c.get("times") or []:
            k = (c.get("esporte"), slug(t["nome"]))
            grupos_t.setdefault(k, []).append((c, t))
    for (esp, sl), membros in grupos_t.items():
        if len({c["id"] for c, _ in membros}) < 2:
            continue
        chave = f"time-{sl}"
        vistos_ev, lista = set(), []
        for c, t in membros:
            for e in eventos:
                if e["competicao"] == c["id"] and (t["id"] in e.get("times", []) or (e["tipo"] == "playoff" and not e.get("times"))):
                    idk = (e["competicao"], e["inicio"], e.get("sessao"), e.get("evento"))
                    if idk not in vistos_ev:
                        vistos_ev.add(idk); lista.append(e)
        lista.sort(key=lambda e: e["inicio"])
        nome_t = membros[0][1]["nome"]
        texto = montar_ics(f"{nome_t} 2027", lista, comps)
        (OUT_ICS / f"{chave}.ics").write_text(texto, encoding="utf-8", newline="")
        feeds[chave] = {"arquivo": f"ics/{chave}.ics", "eventos": len(lista), "rotulo": nome_t, "nome": f"{nome_t} 2027", "comps": [c["id"] for c, _ in membros]}
        for c, t in membros:
            times_unidos[f"{c['id']}:{t['id']}"] = chave
    esportes = json.loads((DATA / "esportes.json").read_text(encoding="utf-8"))
    for sp in esportes:
        ids = {c["id"] for c in comps_lista if c.get("esporte") == sp["id"]}
        lista = [e for e in eventos if e["competicao"] in ids]
        if not lista:
            continue
        chave = f"esporte-{sp['id']}"
        texto = montar_ics(f"{sp['nome']} – Calendário Esportivo", lista, comps)
        (OUT_ICS / f"{chave}.ics").write_text(texto, encoding="utf-8", newline="")
        feeds[chave] = {"arquivo": f"ics/{chave}.ics", "eventos": len(lista), "rotulo": sp["nome"], "nome": f"{sp['nome']} – Calendário Esportivo", "esporte_ids": sorted(ids)}
    grandes = [e for e in eventos if e.get("grande")]
    if grandes:
        texto = montar_ics("Grandes eventos 2027", grandes, comps)
        (OUT_ICS / "grandes-eventos.ics").write_text(texto, encoding="utf-8", newline="")
        feeds["grandes-eventos"] = {"arquivo": "ics/grandes-eventos.ics", "eventos": len(grandes), "rotulo": "Grandes eventos", "nome": "Grandes eventos 2027", "grandes": True}
    tudo = montar_ics("Calendário Esportivo 2027", eventos, comps)
    (OUT_ICS / "tudo.ics").write_text(tudo, encoding="utf-8", newline="")
    feeds["tudo"] = {"arquivo": "ics/tudo.ics", "eventos": len(eventos), "rotulo": "tudo", "nome": "Calendário Esportivo 2027"}

    for c in comps_lista:
        pz = posicoes(c)
        if pz:
            c["posicoes"] = pz
    dados = {
        "gerado_em": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": base,
        "competicoes": comps_lista,
        "eventos": [dict(e, destaque=destaque(e, comps[e["competicao"]])) for e in eventos],
        "feeds": feeds,
        "times_unidos": times_unidos,
        "opcoes_feed": opcoes,
        "esportes": esportes,
        "times_feed": times_feed,
        "logos": logos_para_saida(),
        "logos_local": bool(os.environ.get("ARTIFACT")),
        "cores_times": json.loads((DATA / "cores_times.json").read_text(encoding="utf-8")) if (DATA / "cores_times.json").exists() else {},
    }
    tpl = (ROOT / "src" / "index.template.html").read_text(encoding="utf-8")
    js = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    destino = pathlib.Path(os.environ["ARTIFACT"]) if os.environ.get("ARTIFACT") else ROOT / "index.html"
    destino.write_text(tpl.replace("/*__DADOS__*/null", js), encoding="utf-8")
    print(f"{len(eventos)} eventos, {len(feeds)} feeds .ics, base_url={base or '(não definida)'}")


if __name__ == "__main__":
    main()
