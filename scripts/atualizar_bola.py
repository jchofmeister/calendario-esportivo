"""Atualiza NBA e NFL a partir das fontes oficiais (roda no GitHub Actions).

- NBA: tabela oficial (cdn.nba.com, scheduleLeagueV2) -> jogos de 2027 com TV nacional dos EUA.
- NFL: API pública da ESPN (scoreboard por data) -> jogos de 2027, incluindo playoffs e,
  quando sair, a temporada 2027.
- Classificação: API pública da ESPN (standings) -> tabelas nas páginas das ligas.

Em caso de erro ou resposta incompleta, mantém os dados atuais (não apaga nada).
"""
import json
import pathlib
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVT = ROOT / "data" / "eventos"
COMPS = ROOT / "data" / "competicoes.json"
sys.path.insert(0, str(ROOT / "scripts"))
from gerar_nba_nfl import NBA, NFL, jogo, INICIO_2027  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (calendario-esportivo)"}
FIM_2027 = datetime(2028, 1, 1, 3, tzinfo=timezone.utc)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def utc(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def nba_jogos():
    dados = get("https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json")
    evs = []
    for dia in dados["leagueSchedule"]["gameDates"]:
        for g in dia["games"]:
            ini = utc(g["gameDateTimeUTC"])
            if not (INICIO_2027 <= ini < FIM_2027):
                continue
            vis, man = g["awayTeam"].get("teamTricode"), g["homeTeam"].get("teamTricode")
            label = (g.get("gameLabel") or "").strip()
            tv = ", ".join(b.get("broadcasterDisplay", "") for b in g.get("broadcasters", {}).get("nationalBroadcasters", []))
            if vis in NBA and man in NBA:
                fase = label or ("Playoffs" if g.get("gameId", "").startswith("004") else "Temporada regular")
                tipo = "playoff" if g.get("gameId", "")[:3] in ("004", "005") else "jogo"
                local = f"{g.get('arenaName', '')}, {g.get('arenaCity', '')}".strip(", ")
                evs.append(jogo("nba", 0, tipo, ini, 150, vis, man, NBA, fase, local or "EUA", tv))
    return evs


def nfl_jogos():
    evs = []
    for ano in (2027,):
        dados = get(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={ano}0101-{ano}1231&limit=1000")
        for ev in dados.get("events", []):
            ini = utc(ev["date"])
            if not (INICIO_2027 <= ini < FIM_2027):
                continue
            comp = ev["competitions"][0]
            lados = {c["homeAway"]: c["team"]["abbreviation"] for c in comp["competitors"]}
            vis, man = lados.get("away"), lados.get("home")
            tipo = "playoff" if ev.get("season", {}).get("type") == 3 else "jogo"
            fase = ev.get("week", {}).get("text") or ("Playoffs" if tipo == "playoff" else "Temporada regular")
            tv = ", ".join(n for b in comp.get("broadcasts", []) for n in b.get("names", []))
            local = comp.get("venue", {}).get("fullName", "EUA")
            sem_hora = comp.get("timeValid") is False
            if vis in NFL and man in NFL:
                e = jogo("nfl", 0, tipo, ini, 210, vis, man, NFL, fase, local, tv, estimado=sem_hora)
                evs.append(e)
    return evs


def mesclar(nome, novos, minimo):
    arq = EVT / f"{nome}.json"
    atuais = json.loads(arq.read_text(encoding="utf-8"))
    if len(novos) < minimo:
        print(f"{nome}: só {len(novos)} jogos na fonte; mantidos os dados atuais")
        return
    # mantém os eventos especiais e as datas ainda sem confronto (playoffs a definir)
    especiais = [e for e in atuais if not e.get("times")]
    chaves = {(e["inicio"][:10], e["tipo"]) for e in novos if e["tipo"] == "playoff"}
    especiais = [e for e in especiais if not (e["tipo"] == "playoff" and e["inicio"][:10] in {k[0] for k in chaves})]
    todos = sorted(novos + especiais, key=lambda e: e["inicio"])
    for i, e in enumerate(todos, 1):
        e["etapa"] = i
    arq.write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{nome}: {len(novos)} jogos + {len(especiais)} datas especiais")


def classificacao(esporte, liga):
    dados = get(f"https://site.api.espn.com/apis/v2/sports/{esporte}/{liga}/standings")
    tabelas = []
    for conf in dados.get("children", []):
        linhas = []
        for ent in conf.get("standings", {}).get("entries", []):
            st = {s["name"]: s.get("displayValue", "") for s in ent.get("stats", [])}
            linhas.append([ent["team"]["displayName"], st.get("wins", ""), st.get("losses", ""),
                           st.get("winPercent", st.get("winPercentage", ""))])
        linhas.sort(key=lambda r: -float(r[3] or 0))
        if linhas:
            tabelas.append({"titulo": f"Classificação – {conf.get('name', '')}",
                            "colunas": ["Time", "V", "D", "%"],
                            "linhas": [[f"{i}. {r[0]}", r[1], r[2], r[3]] for i, r in enumerate(linhas, 1)]})
    return tabelas


def main():
    for nome, func, minimo in (("nba", nba_jogos, 300), ("nfl", nfl_jogos, 10)):
        try:
            mesclar(nome, func(), minimo)
        except Exception as ex:  # noqa: BLE001
            print(f"{nome}: falha ao atualizar ({ex}); mantidos os dados atuais")
    comps = json.loads(COMPS.read_text(encoding="utf-8"))
    for c in comps:
        if c["id"] in ("nba", "nfl"):
            try:
                tab = classificacao("basketball" if c["id"] == "nba" else "football", c["id"])
                if tab:
                    c["tabelas"] = tab
                    c["atualizado_em"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            except Exception as ex:  # noqa: BLE001
                print(f"{c['id']}: classificação indisponível ({ex})")
    COMPS.write_text(json.dumps(comps, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
