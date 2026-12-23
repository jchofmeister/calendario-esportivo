"""Gera as 5 grandes ligas europeias (2026-27) a partir do openfootball/football.json.

Tabela de jogos: https://github.com/openfootball/football.json (domínio público).
Baixa a versão mais nova do GitHub; se falhar, usa a cópia em data/referencia/openfootball.
Ligas sem horário definido entram como dia inteiro (as ligas marcam os horários
para TV poucas semanas antes). Classificação: ESPN, copiada em 20-21/12/2026.
"""
import json
import pathlib
import unicodedata
import re
import urllib.request
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REF = DATA / "referencia" / "openfootball"
HOJE = date(2026, 12, 21)
URL = "https://raw.githubusercontent.com/openfootball/football.json/master/2026-27/{}.json"

LIGAS = [
    dict(id="premier-league", arq="en.1", nome="Premier League", sigla="Premier", tz="Europe/London", local="Inglaterra",
         assistir=["ESPN e Disney+"], espn="eng.1",
         desc="O Campeonato Inglês: 20 clubes, 38 rodadas, de agosto a maio."),
    dict(id="la-liga", arq="es.1", nome="La Liga", sigla="La Liga", tz="Europe/Madrid", local="Espanha",
         assistir=["ESPN e Disney+"], espn="esp.1",
         desc="O Campeonato Espanhol: 20 clubes, 38 rodadas, de agosto a maio."),
    dict(id="serie-a", arq="it.1", nome="Serie A (Itália)", sigla="Serie A", tz="Europe/Rome", local="Itália",
         assistir=["ESPN e Disney+", "CazéTV (alguns jogos)"], espn="ita.1",
         desc="O Campeonato Italiano: 20 clubes, 38 rodadas, de agosto a maio."),
    dict(id="bundesliga", arq="de.1", nome="Bundesliga", sigla="Bundesliga", tz="Europe/Berlin", local="Alemanha",
         assistir=["CazéTV", "OneFootball"], espn="ger.1",
         desc="O Campeonato Alemão: 18 clubes, 34 rodadas, com pausa de inverno entre o fim de dezembro e meados de janeiro."),
    dict(id="ligue-1", arq="fr.1", nome="Ligue 1", sigla="Ligue 1", tz="Europe/Paris", local="França",
         assistir=["CazéTV"], espn="fra.1",
         desc="O Campeonato Francês: 18 clubes, 34 rodadas, de agosto a maio."),
]

# Nomes curtos em português
NOMES = {
    "AFC Bournemouth": "Bournemouth", "Brighton & Hove Albion FC": "Brighton", "Hull City AFC": "Hull City",
    "Manchester City FC": "Manchester City", "Manchester United FC": "Manchester United", "Newcastle United FC": "Newcastle",
    "Nottingham Forest FC": "Nottingham Forest", "Tottenham Hotspur FC": "Tottenham", "Sunderland AFC": "Sunderland",
    "Ipswich Town FC": "Ipswich", "Leeds United FC": "Leeds", "Coventry City FC": "Coventry", "Crystal Palace FC": "Crystal Palace",
    "CA Osasuna": "Osasuna", "Club Atlético de Madrid": "Atlético de Madrid", "Deportivo Alavés": "Alavés", "FC Barcelona": "Barcelona",
    "RC Celta de Vigo": "Celta", "RC Deportivo La Coruña": "Deportivo La Coruña", "RCD Espanyol de Barcelona": "Espanyol",
    "Rayo Vallecano de Madrid": "Rayo Vallecano", "Real Betis Balompié": "Real Betis", "Real Madrid CF": "Real Madrid",
    "Real Racing Club de Santander": "Racing Santander", "Paris FC": "Paris FC", "Levante UD": "Levante", "Real Sociedad de Fútbol": "Real Sociedad", "Málaga CF": "Málaga",
    "AC Milan": "Milan", "AC Monza": "Monza", "ACF Fiorentina": "Fiorentina", "AS Roma": "Roma", "Atalanta BC": "Atalanta",
    "Bologna FC 1909": "Bologna", "Cagliari Calcio": "Cagliari", "Como 1907": "Como", "FC Internazionale Milano": "Inter de Milão",
    "Frosinone Calcio": "Frosinone", "Genoa CFC": "Genoa", "Juventus FC": "Juventus", "Parma Calcio 1913": "Parma", "SS Lazio": "Lazio",
    "SSC Napoli": "Napoli", "Torino FC": "Torino", "US Lecce": "Lecce", "US Sassuolo Calcio": "Sassuolo", "Udinese Calcio": "Udinese",
    "Venezia FC": "Venezia",
    "1. FC Köln": "Colônia", "1. FC Union Berlin": "Union Berlin", "1. FSV Mainz 05": "Mainz", "Bayer 04 Leverkusen": "Bayer Leverkusen",
    "Borussia Mönchengladbach": "Borussia M'gladbach", "FC Augsburg": "Augsburg", "FC Bayern München": "Bayern de Munique",
    "FC Schalke 04": "Schalke 04", "Hamburger SV": "Hamburgo", "SC Freiburg": "Freiburg", "SC Paderborn 07": "Paderborn",
    "SV 07 Elversberg": "Elversberg", "SV Werder Bremen": "Werder Bremen", "TSG 1899 Hoffenheim": "Hoffenheim", "VfB Stuttgart": "Stuttgart",
    "AJ Auxerre": "Auxerre", "AS Monaco FC": "Monaco", "Angers SCO": "Angers", "ES Troyes AC": "Troyes", "FC Lorient": "Lorient",
    "Le Havre AC": "Le Havre", "Le Mans FC": "Le Mans", "Lille OSC": "Lille", "OGC Nice": "Nice", "Olympique Lyonnais": "Lyon",
    "Olympique de Marseille": "Olympique de Marselha", "Paris Saint-Germain FC": "Paris Saint-Germain", "RC Strasbourg Alsace": "Strasbourg",
    "Racing Club de Lens": "Lens", "Stade Brestois 29": "Brest", "Stade Rennais FC 1901": "Rennes", "Toulouse FC": "Toulouse",
}


def nome(t):
    return NOMES.get(t) or re.sub(r"\s+(FC|AFC|CF)$", "", t)


def sid(t):
    s = unicodedata.normalize("NFD", nome(t)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").upper()


# Classificação (ESPN): (time, J, V, E, D, SG, Pts)
TABELAS = {
    "premier-league": ("20/12/2026", """Arsenal,16,11,4,1,+14,37
Manchester City,16,9,4,3,+11,31
Brighton,16,9,3,4,+21,30
Liverpool,16,8,5,3,+7,29
Leeds,16,7,6,3,+10,27
Brentford,16,6,7,3,+12,25
Newcastle,16,7,4,5,+4,25
Hull City,16,6,6,4,+6,24
Chelsea,15,7,2,6,+3,23
Bournemouth,16,6,5,5,0,23
Aston Villa,15,5,7,3,+4,22
Tottenham,16,5,5,6,0,20
Nottingham Forest,16,4,6,6,-4,18
Everton,16,4,6,6,-5,18
Coventry,16,5,1,10,-17,16
Sunderland,16,3,5,8,-11,14
Fulham,16,2,7,7,-8,13
Crystal Palace,16,3,3,10,-16,12
Ipswich,16,3,3,10,-17,12
Manchester United,16,2,5,9,-14,11"""),
    "la-liga": ("20/12/2026", """Barcelona,18,17,0,1,+53,51
Real Madrid,18,14,1,3,+33,43
Atlético de Madrid,18,12,2,4,+17,38
Real Betis,16,9,4,3,+5,31
Sevilla,17,8,5,4,+9,29
Villarreal,17,8,3,6,+8,27
Real Sociedad,18,8,1,9,-9,25
Athletic Club,16,6,6,4,+9,24
Alavés,17,6,6,5,+3,24
Espanyol,17,5,6,6,+2,21
Rayo Vallecano,17,6,3,8,-11,21
Racing Santander,17,6,3,8,-15,21
Deportivo La Coruña,17,4,7,6,-7,19
Osasuna,17,5,4,8,-15,19
Valencia,17,4,5,8,-10,17
Getafe,17,4,4,9,-17,16
Celta,17,2,8,7,-7,14
Levante,17,2,7,8,-9,13
Elche,17,2,6,9,-11,12
Málaga,17,0,5,12,-28,5"""),
    "serie-a": ("20/12/2026", """Lazio,16,13,3,0,+25,42
Inter de Milão,16,11,4,1,+23,37
Milan,16,10,5,1,+16,35
Roma,16,10,3,3,+24,33
Como,16,10,3,3,+12,33
Juventus,16,8,3,5,+10,27
Frosinone,16,8,3,5,+5,27
Bologna,15,6,4,5,+2,22
Atalanta,15,6,4,5,+1,22
Napoli,15,5,5,5,+4,20
Genoa,15,5,2,8,-10,17
Cagliari,15,5,2,8,-10,17
Torino,15,4,4,7,-4,16
Monza,15,5,1,9,-6,16
Sassuolo,16,4,3,9,-12,15
Lecce,16,4,1,11,-18,13
Fiorentina,15,3,3,9,-11,12
Venezia,15,3,2,10,-16,11
Parma,16,3,2,11,-18,11
Udinese,15,2,3,10,-17,9"""),
    "bundesliga": ("20/12/2026", """Bayer Leverkusen,14,10,1,3,+16,31
Freiburg,14,9,3,2,+15,30
Borussia Dortmund,14,9,3,2,+10,30
Bayern de Munique,14,8,5,1,+21,29
RB Leipzig,14,8,1,5,+15,25
Augsburg,14,6,3,5,+7,21
Elversberg,14,6,2,6,-1,20
Eintracht Frankfurt,14,5,5,4,-6,20
Hoffenheim,14,6,1,7,0,19
Werder Bremen,14,5,4,5,0,19
Colônia,14,4,5,5,+2,17
Mainz,14,5,2,7,-3,17
Stuttgart,14,5,2,7,-3,17
Hamburgo,14,5,2,7,-15,17
Paderborn,14,3,4,7,-5,13
Schalke 04,14,3,4,7,-11,13
Union Berlin,14,1,4,9,-25,7
Borussia M'gladbach,14,1,3,10,-17,6"""),
    "ligue-1": ("20/12/2026", """Paris Saint-Germain,14,11,2,1,+19,35
Olympique de Marselha,14,9,0,5,+11,27
Paris FC,14,7,3,4,+8,24
Lyon,14,7,2,5,+5,23
Monaco,14,6,5,3,+3,23
Rennes,14,7,2,5,+2,23
Lille,14,6,4,4,+3,22
Lorient,14,6,4,4,+3,22
Brest,14,6,3,5,+6,21
Lens,14,6,2,6,+5,20
Nice,14,6,2,6,+3,20
Toulouse,14,4,6,4,0,18
Le Mans,14,3,6,5,-7,15
Troyes,14,4,2,8,-11,14
Strasbourg,14,4,1,9,-6,13
Auxerre,14,3,4,7,-13,13
Angers,14,3,2,9,-17,11
Le Havre,14,2,2,10,-14,8"""),
}


def sid_nome(n):
    s = unicodedata.normalize("NFD", n).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").upper()


def carregar(arq):
    try:
        with urllib.request.urlopen(URL.format(arq), timeout=20) as r:
            dados = json.loads(r.read().decode("utf-8"))
        (REF / f"{arq}.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        return dados
    except Exception as ex:  # sem rede: usa a cópia
        print("  usando cópia local de", arq, "-", ex)
        return json.loads((REF / f"{arq}.json").read_text(encoding="utf-8"))


def main():
    comps_p = DATA / "competicoes.json"
    comps = json.loads(comps_p.read_text(encoding="utf-8"))
    ids = {l["id"] for l in LIGAS}
    comps = [c for c in comps if c["id"] not in ids]
    total = 0
    for L in LIGAS:
        dados = carregar(L["arq"])
        tz = ZoneInfo(L["tz"])
        evs, times = [], {}
        for m in dados["matches"]:
            d = date.fromisoformat(m["date"])
            if d < HOJE:
                continue
            a, b = m["team1"], m["team2"]
            ia, ib = sid(a), sid(b)
            times[ia], times[ib] = nome(a), nome(b)
            rod = m["round"].replace("Matchday", "Rodada")
            e = {"competicao": L["id"], "etapa": 0, "tipo": "jogo", "sessao": f"{nome(a)} x {nome(b)}", "evento": rod,
                 "local": L["local"], "times": [ia, ib], "uid": f"{L['id']}-2027-{ia.lower()}-{ib.lower()}"}
            if m.get("time"):
                h, mi = map(int, m["time"].split(":"))
                ini = datetime(d.year, d.month, d.day, h, mi, tzinfo=tz).astimezone(timezone.utc)
                e.update(inicio=ini.strftime("%Y-%m-%dT%H:%M:%SZ"), fim=(ini + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         horario_estimado=d > HOJE + timedelta(days=21))
                if e["horario_estimado"]:
                    e["obs"] = "Data e horário podem mudar por causa da TV."
            else:
                e.update(inicio=d.isoformat(), fim=(d + timedelta(days=1)).isoformat(), dia_inteiro=True, horario_estimado=True,
                         obs="Data prevista da rodada; o dia e o horário de cada jogo saem algumas semanas antes.")
            evs.append(e)
        evs.sort(key=lambda e: e["inicio"])
        for i, e in enumerate(evs, 1):
            e["etapa"] = i
        (DATA / "eventos" / f"{L['id']}.json").write_text(json.dumps(evs, ensure_ascii=False, indent=1), encoding="utf-8")
        total += len(evs)
        quando, tab = TABELAS[L["id"]]
        linhas = []
        for i, l in enumerate(tab.splitlines(), 1):
            t, j, v, em, dr, sg, p = l.split(",")
            linhas.append([str(i), t, j, v, em, dr, sg, p])
        fim = max(e["inicio"][:10] for e in evs)
        comps.append({
            "id": L["id"], "nome": L["nome"], "sigla": L["sigla"], "tipo": "bola", "esporte": "futebol", "subtipo": "Ligas europeias",
            "regiao": "europa", "popularidade": "alta", "descricao": L["desc"],
            "temporada": f"Temporada 2026-27 · até {date.fromisoformat(fim):%d/%m/%Y}",
            "horarios": "Jogos com horário vêm da tabela oficial; os demais marcam só a data prevista da rodada.",
            "onde_assistir": L["assistir"], "atualizacao": "Automática (openfootball, diária)",
            "destaques": [f"{len(evs)} jogos a partir de 21/12/2026", f"Líder em {quando}: {linhas[0][1]} ({linhas[0][7]} pts)"],
            "equipes": [], "times": [{"id": k, "nome": v} for k, v in sorted(times.items(), key=lambda x: x[1])], "rotulo_times": "time",
            "espn": L["espn"],
            "grandes": [sid_nome(r[1]) for r in linhas[:7]],
            "tabelas": [{"titulo": f"Classificação em {quando}", "colunas": ["#", "Time", "J", "V", "E", "D", "SG", "Pts"], "linhas": linhas}],
            "fontes": [{"nome": "Tabela de jogos – openfootball/football.json", "url": f"https://github.com/openfootball/football.json/blob/master/2026-27/{L['arq']}.json"},
                       {"nome": "Classificação – ESPN", "url": f"https://www.espn.com/soccer/standings/_/league/{L['espn']}"}],
        })
    comps_p.write_text(json.dumps(comps, ensure_ascii=False, indent=2), encoding="utf-8")
    print(total, "jogos das 5 ligas")


if __name__ == "__main__":
    main()
