"""Gera data/eventos/nba.json e nfl.json.

NBA: tabela oficial 2026-27 (jogos a partir de 01/01/2027, horário de Brasília),
transcrita em data/referencia/nba_2027.txt a partir de sporting-events.org (que
reproduz a tabela oficial da NBA). O script atualizar_bola.py troca isso pelos
dados oficiais da NBA quando roda no GitHub Actions.

NFL: semanas 17 e 18 da temporada 2026 (janeiro/2027, ESPN), playoffs e Super Bowl LXI.
A temporada 2027 (set-dez) entra quando a NFL divulgar a tabela (em maio).
"""
import json
import pathlib
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = ROOT / "data" / "referencia"
OUT = ROOT / "data" / "eventos"
BRT = timezone(timedelta(hours=-3))
INICIO_2027 = datetime(2026, 12, 21, 12, tzinfo=BRT)  # a partir de hoje: inclui o restante de 2026

NBA = {
    "ATL": ("Hawks", "Atlanta Hawks"), "BOS": ("Celtics", "Boston Celtics"), "BKN": ("Nets", "Brooklyn Nets"),
    "CHA": ("Hornets", "Charlotte Hornets"), "CHI": ("Bulls", "Chicago Bulls"), "CLE": ("Cavaliers", "Cleveland Cavaliers"),
    "DAL": ("Mavericks", "Dallas Mavericks"), "DEN": ("Nuggets", "Denver Nuggets"), "DET": ("Pistons", "Detroit Pistons"),
    "GSW": ("Warriors", "Golden State Warriors"), "HOU": ("Rockets", "Houston Rockets"), "IND": ("Pacers", "Indiana Pacers"),
    "LAC": ("Clippers", "LA Clippers"), "LAL": ("Lakers", "Los Angeles Lakers"), "MEM": ("Grizzlies", "Memphis Grizzlies"),
    "MIA": ("Heat", "Miami Heat"), "MIL": ("Bucks", "Milwaukee Bucks"), "MIN": ("Timberwolves", "Minnesota Timberwolves"),
    "NOP": ("Pelicans", "New Orleans Pelicans"), "NYK": ("Knicks", "New York Knicks"), "OKC": ("Thunder", "Oklahoma City Thunder"),
    "ORL": ("Magic", "Orlando Magic"), "PHI": ("76ers", "Philadelphia 76ers"), "PHX": ("Suns", "Phoenix Suns"),
    "POR": ("Trail Blazers", "Portland Trail Blazers"), "SAC": ("Kings", "Sacramento Kings"), "SAS": ("Spurs", "San Antonio Spurs"),
    "TOR": ("Raptors", "Toronto Raptors"), "UTA": ("Jazz", "Utah Jazz"), "WAS": ("Wizards", "Washington Wizards"),
}
NBA_DIV = [
    ("Leste · Atlântico", ["BOS", "BKN", "NYK", "PHI", "TOR"]),
    ("Leste · Central", ["CHI", "CLE", "DET", "IND", "MIL"]),
    ("Leste · Sudeste", ["ATL", "CHA", "MIA", "ORL", "WAS"]),
    ("Oeste · Noroeste", ["DEN", "MIN", "OKC", "POR", "UTA"]),
    ("Oeste · Pacífico", ["GSW", "LAC", "LAL", "PHX", "SAC"]),
    ("Oeste · Sudoeste", ["DAL", "HOU", "MEM", "NOP", "SAS"]),
]
NBA_TV = {"A": "ABC, ESPN", "E": "ESPN", "B": "ABC", "N": "NBC", "S": "NBCSN", "P": "Prime Video", "T": "NBA TV", "-": ""}

NFL = {
    "ARI": ("Cardinals", "Arizona Cardinals"), "ATL": ("Falcons", "Atlanta Falcons"), "BAL": ("Ravens", "Baltimore Ravens"),
    "BUF": ("Bills", "Buffalo Bills"), "CAR": ("Panthers", "Carolina Panthers"), "CHI": ("Bears", "Chicago Bears"),
    "CIN": ("Bengals", "Cincinnati Bengals"), "CLE": ("Browns", "Cleveland Browns"), "DAL": ("Cowboys", "Dallas Cowboys"),
    "DEN": ("Broncos", "Denver Broncos"), "DET": ("Lions", "Detroit Lions"), "GB": ("Packers", "Green Bay Packers"),
    "HOU": ("Texans", "Houston Texans"), "IND": ("Colts", "Indianapolis Colts"), "JAX": ("Jaguars", "Jacksonville Jaguars"),
    "KC": ("Chiefs", "Kansas City Chiefs"), "LV": ("Raiders", "Las Vegas Raiders"), "LAC": ("Chargers", "Los Angeles Chargers"),
    "LAR": ("Rams", "Los Angeles Rams"), "MIA": ("Dolphins", "Miami Dolphins"), "MIN": ("Vikings", "Minnesota Vikings"),
    "NE": ("Patriots", "New England Patriots"), "NO": ("Saints", "New Orleans Saints"), "NYG": ("Giants", "New York Giants"),
    "NYJ": ("Jets", "New York Jets"), "PHI": ("Eagles", "Philadelphia Eagles"), "PIT": ("Steelers", "Pittsburgh Steelers"),
    "SF": ("49ers", "San Francisco 49ers"), "SEA": ("Seahawks", "Seattle Seahawks"), "TB": ("Buccaneers", "Tampa Bay Buccaneers"),
    "TEN": ("Titans", "Tennessee Titans"), "WSH": ("Commanders", "Washington Commanders"),
}
NFL_DIV = [
    ("AFC Leste", ["BUF", "MIA", "NE", "NYJ"]), ("AFC Norte", ["BAL", "CIN", "CLE", "PIT"]),
    ("AFC Sul", ["HOU", "IND", "JAX", "TEN"]), ("AFC Oeste", ["DEN", "KC", "LV", "LAC"]),
    ("NFC Leste", ["DAL", "NYG", "PHI", "WSH"]), ("NFC Norte", ["CHI", "DET", "GB", "MIN"]),
    ("NFC Sul", ["ATL", "CAR", "NO", "TB"]), ("NFC Oeste", ["ARI", "LAR", "SF", "SEA"]),
]


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def jogo(comp, n, tipo, ini_utc, minutos, vis, man, nomes, fase, local, tv="", estimado=False):
    ev = {
        "competicao": comp, "etapa": n, "tipo": tipo,
        "sessao": f"{nomes[vis][0]} @ {nomes[man][0]}",
        "evento": fase, "local": local,
        "inicio": iso(ini_utc), "fim": iso(ini_utc + timedelta(minutes=minutos)),
        "horario_estimado": estimado, "times": [vis, man],
        "uid": f"{comp}-{ini_utc.strftime('%Y%m%d')}-{vis}-{man}".lower(),
    }
    if tv:
        ev["obs"] = f"TV nos EUA: {tv}"
    return ev


def especial(comp, n, tipo, sessao, evento, local, ini_utc=None, minutos=0, dia=None, ate=None, estimado=True, obs=""):
    ev = {"competicao": comp, "etapa": n, "tipo": tipo, "sessao": sessao, "evento": evento, "local": local,
          "horario_estimado": estimado, "times": []}
    if dia:
        d0 = datetime.fromisoformat(dia)
        d1 = datetime.fromisoformat(ate or dia) + timedelta(days=1)
        ev.update(inicio=d0.strftime("%Y-%m-%d"), fim=d1.strftime("%Y-%m-%d"), dia_inteiro=True)
    else:
        ev.update(inicio=iso(ini_utc), fim=iso(ini_utc + timedelta(minutes=minutos)))
    if obs:
        ev["obs"] = obs
    return ev


def gerar_nba():
    evs, n = [], 0
    linhas = [(2026, l) for l in (REF / "nba_2026.txt").read_text(encoding="utf-8").splitlines()]
    linhas += [(2027, l) for l in (REF / "nba_2027.txt").read_text(encoding="utf-8").splitlines()]
    for ano, linha in linhas:
        if not linha or linha.startswith("#"):
            continue
        p = linha.split()
        md, hm, vis, man, tv = p[:5]
        cidade = " ".join(p[5:])
        if ano == 2026 and md.startswith("01"):
            ano = 2027
        ini = datetime(ano, int(md[:2]), int(md[2:]), int(hm[:2]), int(hm[2:]), tzinfo=timezone.utc)
        if ini < INICIO_2027:
            continue
        n += 1
        local = {"Paris": "Accor Arena, Paris (França)", "Manchester": "Co-op Live, Manchester (Inglaterra)",
                 "Austin": "Austin, Texas (EUA)"}.get(cidade, NBA[man][1].replace("LA Clippers", "Los Angeles Clippers").replace("Portland Trail Blazers", "Portland Blazers").rsplit(" ", 1)[0] + " (EUA)")
        evs.append(jogo("nba", n, "jogo", ini, 150, vis, man, NBA, "Temporada regular", local, NBA_TV[tv]))
    n += 1
    evs.append(especial("nba", n, "evento", "All-Star Game", "76º All-Star Game · EUA x Mundo",
                        "Mortgage Matchup Center, Phoenix (EUA)", dia="2027-02-21",
                        obs="Fim de semana All-Star: 19 a 21/02. Horário ainda não divulgado."))
    n += 1
    evs.append(especial("nba", n, "playoff", "Play-in", "Torneio play-in (7º a 10º de cada conferência)",
                        "EUA", dia="2027-04-13", ate="2027-04-16", obs="Confrontos e horários definidos após 11/04."))
    n += 1
    evs.append(especial("nba", n, "playoff", "Início dos playoffs", "Playoffs 2027 – 1ª rodada",
                        "EUA", dia="2027-04-17", obs="Chaveamento e horários definidos após o play-in. Finais em junho."))
    return evs


def gerar_nfl():
    evs, n = [], 0
    et = lambda y, m, d, h, mi: datetime(y, m, d, h, mi, tzinfo=timezone(timedelta(hours=-5)))
    u = lambda m, d, h, mi, y=2026: datetime(y, m, d, h, mi, tzinfo=timezone.utc)
    # Restante de 2026: segunda-feira da semana 15 e semana 16 (ESPN, horários oficiais)
    dez = [
        (u(12, 22, 1, 15), "NE", "KC", "ESPN/ABC", "Semana 15"),
        (u(12, 25, 1, 15), "HOU", "PHI", "Prime Video", "Semana 16"),
        (u(12, 25, 18, 0), "GB", "CHI", "Netflix", "Semana 16 · Natal"),
        (u(12, 25, 21, 30), "BUF", "DEN", "Netflix", "Semana 16 · Natal"),
        (u(12, 26, 1, 15), "LAR", "SEA", "FOX", "Semana 16 · Natal"),
        (u(12, 26, 21, 30), "CIN", "IND", "NFL Network", "Semana 16"),
        (u(12, 27, 1, 0), "WSH", "MIN", "NFL Network", "Semana 16"),
        *[(u(12, 27, 18, 0), v, m, tv, "Semana 16") for v, m, tv in [("TB", "ATL", "CBS"), ("LAC", "MIA", "FOX"), ("ARI", "NO", "FOX"),
                                                                     ("NE", "NYJ", "CBS"), ("CAR", "PIT", "FOX"), ("CLE", "BAL", "CBS")]],
        (u(12, 27, 21, 5), "TEN", "LV", "FOX", "Semana 16"),
        (u(12, 27, 21, 25), "SF", "KC", "CBS", "Semana 16"),
        (u(12, 28, 1, 20), "JAX", "DAL", "NBC", "Semana 16"),
        (u(12, 29, 1, 15), "NYG", "DET", "ESPN", "Semana 16"),
    ]
    for ini, v, m, tv, sem in dez:
        if ini < INICIO_2027:
            continue
        n += 1
        evs.append(jogo("nfl", n, "jogo", ini, 210, v, m, NFL, "Temporada regular · " + sem, NFL[m][1] + " (casa)", tv))
    # Semana 17 (ESPN, horários oficiais)
    sem17 = [
        (et(2026, 12, 31, 20, 15), "BAL", "CIN", "Prime Video"),
        *[(et(2027, 1, 3, 13, 0), v, m, tv) for v, m, tv in [("NO", "ATL", "FOX"), ("IND", "CLE", "FOX"), ("NYG", "DAL", "FOX"),
                                                             ("PIT", "TEN", "CBS"), ("BUF", "MIA", "CBS"), ("MIN", "NYJ", "CBS"),
                                                             ("SEA", "CAR", "FOX")]],
        (et(2027, 1, 3, 16, 5), "LV", "ARI", "CBS"),
        (et(2027, 1, 3, 16, 25), "DET", "CHI", "FOX"),
        (et(2027, 1, 3, 20, 20), "PHI", "SF", "NBC"),
        (et(2027, 1, 4, 20, 15), "HOU", "GB", "ESPN"),
    ]
    for ini, v, m, tv in sem17:
        if ini < INICIO_2027:
            continue
        n += 1
        evs.append(jogo("nfl", n, "jogo", ini, 210, v, m, NFL, "Temporada regular · Semana 17", NFL[m][1] + " (casa)", tv))
    for v, m in [("DEN", "NE"), ("KC", "LAC"), ("LAR", "TB"), ("WSH", "JAX")]:
        n += 1
        e = especial("nfl", n, "jogo", f"{NFL[v][0]} @ {NFL[m][0]}", "Temporada regular · Semana 17",
                     NFL[m][1] + " (casa)", dia="2027-01-02", ate="2027-01-03",
                     obs="Jogo flexível: sábado 02/01 ou domingo 03/01, horário a definir pela NFL.")
        e["times"] = [v, m]
        evs.append(e)
    # Semana 18: todos os 16 jogos com data e horário a definir (sáb 09 ou dom 10/01)
    for v, m in [("NYJ", "BUF"), ("CLE", "CIN"), ("LAC", "DEN"), ("DET", "GB"), ("JAX", "IND"), ("LV", "KC"),
                 ("SEA", "LAR"), ("CHI", "MIN"), ("MIA", "NE"), ("TB", "NO"), ("PHI", "NYG"), ("SF", "ARI"),
                 ("DAL", "WSH"), ("ATL", "CAR"), ("PIT", "BAL"), ("TEN", "HOU")]:
        n += 1
        e = especial("nfl", n, "jogo", f"{NFL[v][0]} @ {NFL[m][0]}", "Temporada regular · Semana 18",
                     NFL[m][1] + " (casa)", dia="2027-01-09", ate="2027-01-10",
                     obs="A NFL define dia (sábado 09 ou domingo 10/01) e horário após a semana 17.")
        e["times"] = [v, m]
        evs.append(e)
    # Playoffs: janelas habituais (horário de Brasília = ET + 2h); confrontos definidos após a semana 18
    po = [
        ("Wild Card", et(2027, 1, 16, 16, 30), "Jogo 1"), ("Wild Card", et(2027, 1, 16, 20, 0), "Jogo 2"),
        ("Wild Card", et(2027, 1, 17, 13, 0), "Jogo 3"), ("Wild Card", et(2027, 1, 17, 16, 30), "Jogo 4"),
        ("Wild Card", et(2027, 1, 17, 20, 15), "Jogo 5"), ("Wild Card", et(2027, 1, 18, 20, 15), "Jogo 6"),
        ("Divisional", et(2027, 1, 23, 16, 30), "Jogo 1"), ("Divisional", et(2027, 1, 23, 20, 15), "Jogo 2"),
        ("Divisional", et(2027, 1, 24, 15, 0), "Jogo 3"), ("Divisional", et(2027, 1, 24, 18, 30), "Jogo 4"),
        ("Final da NFC", et(2027, 1, 31, 15, 0), ""), ("Final da AFC", et(2027, 1, 31, 18, 30), ""),
    ]
    for fase, ini, num in po:
        n += 1
        evs.append(especial("nfl", n, "playoff", f"{fase} {num}".strip(), "Playoffs · confronto a definir",
                            "Casa do time de melhor campanha", ini_utc=ini, minutos=210,
                            obs="Janela habitual; a NFL confirma confronto e horário após a rodada anterior."))
    n += 1
    evs.append(especial("nfl", n, "playoff", "Super Bowl LXI", "Campeão da AFC x campeão da NFC",
                        "SoFi Stadium, Inglewood (EUA)", ini_utc=et(2027, 2, 14, 18, 30), minutos=240,
                        estimado=False, obs="TV nos EUA: ESPN/ABC."))
    return evs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for nome, evs in (("nba", gerar_nba()), ("nfl", gerar_nfl())):
        (OUT / f"{nome}.json").write_text(json.dumps(evs, ensure_ascii=False, indent=1), encoding="utf-8")
        print(nome, len(evs))


if __name__ == "__main__":
    main()
