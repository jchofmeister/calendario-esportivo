"""Gera as competições e os eventos dos demais esportes (fase 3).

Datas oficiais divulgadas até 21/12/2026 (CBF, Conmebol, UEFA, ATP/Grand Slams, UCI,
PGA Tour, X Games, Panam Sports). Onde só há datas, os eventos entram como dia inteiro.
Competições sem calendário 2027 entram sem eventos ("a divulgar").
"""
import json
import pathlib
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEM = "Datas oficiais; horários ainda não divulgados."


def ev(comp, n, sessao, evento, ini, fim=None, local="", tipo="evento", obs=""):
    d0 = date.fromisoformat(ini)
    d1 = date.fromisoformat(fim or ini) + timedelta(days=1)
    e = {"competicao": comp, "etapa": n, "tipo": tipo, "sessao": sessao, "evento": evento, "local": local,
         "inicio": d0.isoformat(), "fim": d1.isoformat(), "dia_inteiro": True, "horario_estimado": True}
    if obs:
        e["obs"] = obs
    return e


def C(id, nome, sigla, tipo, esporte, subtipo, regiao, pop, desc, temporada, assistir, destaques, fontes, horarios=SEM):
    return {"id": id, "nome": nome, "sigla": sigla, "tipo": tipo, "esporte": esporte, "subtipo": subtipo,
            "regiao": regiao, "popularidade": pop, "descricao": desc, "temporada": temporada, "horarios": horarios,
            "onde_assistir": assistir, "atualizacao": "Manual", "destaques": destaques, "equipes": [], "tabelas": [],
            "fontes": [{"nome": a, "url": b} for a, b in fontes]}


comps, eventos = [], {}


def add(c, evs):
    comps.append(c)
    eventos[c["id"]] = [ev(c["id"], i, *a, **k) for i, (a, k) in enumerate(evs, 1)]


def E(*a, **k):
    return (a, k)


CBF = ("Calendário 2027 – CBF (O Liberal/Estadão)", "https://www.oliberal.com/esportes/brasileirao-de-2027-vai-comecar-em-27-de-janeiro-e-pausara-para-copa-feminina-veja-calendario-1.1179843")
CONMEBOL = ("Calendário Conmebol 2027 – ABC do ABC", "https://www.abcdoabc.com.br/conmebol-anuncia-calendario-de-2027/")
CONMEBOL2 = ("Calendário Conmebol 2027 – Tribuna de Jundiaí", "https://tribunadejundiai.com.br/mais/esportes/conmebol-anuncia-calendario-de-2027-com-pausa-para-a-copa-feminina-e-finais-em-novembro/")

# ---------------- Futebol ----------------
add(C("brasileirao", "Brasileirão Série A", "Brasileirão", "bola", "futebol", "Clubes – Brasil", "brasil", "alta",
      "Principal campeonato do país, de janeiro a dezembro, com 38 rodadas. Em 2027 para 41 dias pela Copa do Mundo Feminina, que será no Brasil.",
      "27/01 a 01/12/2027", ["TV Globo e Globoplay", "SporTV e Premiere", "Record", "CazéTV", "Prime Video", "GeTV (YouTube)"],
      ["A tabela jogo a jogo sai no início de 2027 e entra aqui assim que for publicada", "Pausa de 24/06 a 25/07 para a Copa do Mundo Feminina", "Sem rodadas nas Datas FIFA"],
      [CBF], "A CBF divulga a tabela detalhada (jogos e horários) antes do início; por enquanto entram as datas-chave."),
    [E("Flamengo x Palmeiras", "Supercopa Rei · jogo único", "2027-01-24", local="A definir (favorito: Mané Garrincha, Brasília)", tipo="playoff"),
     E("1ª rodada", "Abertura do Brasileirão 2027", "2027-01-27"),
     E("Pausa", "Copa do Mundo Feminina (sem jogos)", "2027-06-24", "2027-07-25"),
     E("38ª rodada", "Última rodada", "2027-12-01")])
add(C("copa-do-brasil", "Copa do Brasil", "Copa do Brasil", "bola", "futebol", "Clubes – Brasil", "brasil", "alta",
      "Mata-mata com 128 clubes, de janeiro a dezembro, com final em jogo único.", "06/01 a 05/12/2027",
      ["TV Globo e Globoplay", "SporTV e Premiere", "Prime Video"],
      ["128 clubes", "Das quartas à final, jogos em fins de semana", "Final em jogo único em 05/12"], [CBF]),
    [E("1ª fase", "Início da Copa do Brasil 2027", "2027-01-06"),
     E("Final", "Final em jogo único (local a definir)", "2027-12-05", tipo="playoff")])
add(C("libertadores", "Copa Libertadores", "Libertadores", "bola", "futebol", "Clubes – América do Sul", "america-sul", "alta",
      "O principal torneio de clubes da América do Sul. Em 2027 para durante a Copa do Mundo Feminina.", "03/02 a 27/11/2027",
      ["TV Globo e Globoplay (a confirmar para 2027)", "ESPN e Disney+ (a confirmar para 2027)"],
      ["Final em 27/11 (sede a definir)", "Recopa Sul-Americana: 17 e 24/02"], [CONMEBOL, CONMEBOL2]),
    [E("Fase 1 – ida", "Fase preliminar", "2027-02-03"), E("Fase 1 – volta", "Fase preliminar", "2027-02-10"),
     E("Fase 2 – ida", "Fase preliminar", "2027-02-17"), E("Fase 2 – volta", "Fase preliminar", "2027-02-24"),
     E("Semifinal – ida", "Semifinais", "2027-10-13", tipo="playoff"), E("Semifinal – volta", "Semifinais", "2027-10-20", tipo="playoff"),
     E("Final", "Final em jogo único (sede a definir)", "2027-11-27", tipo="playoff")])
add(C("sul-americana", "Copa Sul-Americana", "Sul-Americana", "bola", "futebol", "Clubes – América do Sul", "america-sul", "media",
      "Segundo torneio de clubes da Conmebol. Em 2027 a primeira fase passa a ter ida e volta.", "03/03 a 20/11/2027",
      ["A confirmar para 2027"], ["Final em 20/11 em Santa Cruz de la Sierra (Bolívia)"], [CONMEBOL, CONMEBOL2]),
    [E("Fase 1 – ida", "Primeira fase", "2027-03-03"), E("Fase 1 – volta", "Primeira fase", "2027-03-10"),
     E("Fase de grupos", "Seis rodadas", "2027-04-07", "2027-05-26"),
     E("Playoffs das oitavas", "Ida e volta", "2027-07-21", "2027-07-28", tipo="playoff"),
     E("Final", "Final em jogo único", "2027-11-20", local="Santa Cruz de la Sierra (Bolívia)", tipo="playoff")])
add(C("selecao", "Seleção Brasileira", "Seleção", "bola", "futebol", "Seleções", "global", "alta",
      "Jogos da Seleção masculina de Carlo Ancelotti. Em 2027 a CBF busca amistosos contra seleções europeias.", "Datas FIFA de 2027",
      ["TV Globo e Globoplay", "SporTV"],
      ["Março: CBF negocia com Suécia, Polônia, República Tcheca, Islândia, Bulgária e Armênia", "Adversários, datas e locais entram quando a CBF confirmar"],
      [("Datas FIFA 2027 – Diário do Nordeste", "https://diariodonordeste.verdesmares.com.br/jogada/copa-libertadores-2027-tera-pausa-durante-a-copa-do-mundo-feminina-veja-o-calendario-1.3786954"),
       ("Amistosos de março – BNews", "https://www.bnewssaopaulo.com.br/noticias/esportes/cbf-negocia-amistosos-com-seis-selecoes-europeias-para-marco.html")],
      "Por enquanto só as janelas da FIFA; cada jogo entra quando for confirmado."),
    [E("Data FIFA", "Dois amistosos (adversários a definir)", "2027-03-22", "2027-03-30"),
     E("Data FIFA", "Janela de junho (adversários a definir)", "2027-06-07", "2027-06-15"),
     E("Data FIFA", "Janela de setembro/outubro", "2027-09-20", "2027-10-05"),
     E("Data FIFA", "Janela de novembro", "2027-11-08", "2027-11-16")])
UCL = ("2026/27 Champions League – UEFA", "https://www.uefa.com/uefachampionsleague/news/02a6-20d57cfcd03e-407c22a7f465-1000/")
add(C("champions", "UEFA Champions League", "Champions", "bola", "futebol", "Clubes – Europa", "europa", "alta",
      "O principal torneio de clubes da Europa. Em 2027 acabam a fase de liga e o mata-mata, com final em Madri.", "19/01 a 05/06/2027",
      ["TNT Sports e HBO Max (a confirmar para 2027)", "SBT (a confirmar para 2027)"],
      ["Final em 05/06 no Estádio Metropolitano, em Madri", "Rodada 8 com os 18 jogos ao mesmo tempo em 27/01"], [UCL],
      "Datas oficiais da UEFA; os jogos costumam ser às 14h45 e 17h de Brasília."),
    [E("Rodada 7", "Fase de liga", "2027-01-19", "2027-01-20"), E("Rodada 8", "Fase de liga (jogos simultâneos)", "2027-01-27"),
     E("Playoffs – ida", "Mata-mata", "2027-02-16", "2027-02-17", tipo="playoff"), E("Playoffs – volta", "Mata-mata", "2027-02-23", "2027-02-24", tipo="playoff"),
     E("Oitavas – ida", "Mata-mata", "2027-03-09", "2027-03-10", tipo="playoff"), E("Oitavas – volta", "Mata-mata", "2027-03-16", "2027-03-17", tipo="playoff"),
     E("Quartas – ida", "Mata-mata", "2027-04-06", "2027-04-07", tipo="playoff"), E("Quartas – volta", "Mata-mata", "2027-04-13", "2027-04-14", tipo="playoff"),
     E("Semifinal – ida", "Mata-mata", "2027-04-27", "2027-04-28", tipo="playoff"), E("Semifinal – volta", "Mata-mata", "2027-05-04", "2027-05-05", tipo="playoff"),
     E("Final", "Final", "2027-06-05", local="Estádio Metropolitano, Madri (Espanha)", tipo="playoff")])

# ---------------- Tênis ----------------
GS = ("Calendário ATP/WTA 2027 – Tennis Majors", "https://www.tennismajors.com/atp/atp-and-wta-2027-calendars-all-the-tournaments-and-dates-of-the-season-868131.html")
for id_, nome, sigla, ini, fim, local, ff, fm, piso in [
        ("australian-open", "Australian Open", "AO", "2027-01-17", "2027-01-31", "Melbourne Park, Melbourne (Austrália)", "2027-01-30", "2027-01-31", "Quadra dura"),
        ("roland-garros", "Roland-Garros", "RG", "2027-05-23", "2027-06-06", "Stade Roland-Garros, Paris (França)", "2027-06-05", "2027-06-06", "Saibro"),
        ("wimbledon", "Wimbledon", "Wimbledon", "2027-06-28", "2027-07-11", "All England Club, Londres (Inglaterra)", "2027-07-10", "2027-07-11", "Grama"),
        ("us-open-tenis", "US Open (tênis)", "US Open", "2027-08-29", "2027-09-12", "Flushing Meadows, Nova York (EUA)", "2027-09-11", "2027-09-12", "Quadra dura")]:
    add(C(id_, nome, sigla, "raquete", "tenis", "Grand Slams", "global", "alta",
          f"Um dos quatro Grand Slams do tênis ({piso.lower()}).", f"{date.fromisoformat(ini):%d/%m} a {date.fromisoformat(fim):%d/%m/%Y}",
          ["ESPN e Disney+"], [f"Chave principal de {date.fromisoformat(ini):%d/%m} a {date.fromisoformat(fim):%d/%m}", f"Piso: {piso}"], [GS]),
        [E("Chave principal", "Torneio (1ª rodada à final)", ini, fim, local=local),
         E("Final feminina", "Final de simples", ff, local=local, tipo="playoff"),
         E("Final masculina", "Final de simples", fm, local=local, tipo="playoff")])

# ---------------- Ciclismo ----------------
UCI = ("Calendário WorldTour 2027 – Cyclingnews", "https://www.cyclingnews.com/pro-cycling/racing/uci-reveals-2027-worldtour-racing-calendars-with-super-world-championships-in-france-forcing-changes/")
for id_, nome, sigla, ini, fim, local, desc in [
        ("giro", "Giro d'Italia", "Giro", "2027-05-08", "2027-05-30", "Itália", "A volta da Itália: três semanas e 21 etapas, a primeira das grandes voltas."),
        ("tour-de-france", "Tour de France", "Tour", "2027-07-02", "2027-07-25", "Edimburgo (Escócia) a Paris", "A maior corrida do ciclismo. Em 2027 larga em Edimburgo e tem 71 km de contrarrelógio."),
        ("vuelta", "La Vuelta a España", "Vuelta", "2027-09-04", "2027-09-26", "Espanha (largada em Santiago de Compostela)", "A volta da Espanha, que em 2027 fica toda em setembro por causa do Mundial.")]:
    add(C(id_, nome, sigla, "resistencia", "ciclismo", "Grandes voltas", "europa", "alta" if sigla == "Tour" else "media",
          desc, f"{date.fromisoformat(ini):%d/%m} a {date.fromisoformat(fim):%d/%m/%Y}", ["ESPN e Disney+ (a confirmar para 2027)"],
          ["21 etapas em três semanas"], [UCI, ("Tour 2027 – Tour Magazin", "https://www.tour-magazin.de/fr/professionnel-cyclisme/actualites/le-point-sur-les-grands-tours-quel-grand-tour-2027-convient-a-qui/")]),
        [E("Grande volta", "21 etapas", ini, fim, local=local), E("Última etapa", "Chegada final", fim, local=local, tipo="playoff")])

# ---------------- Golfe ----------------
PGA = ("Calendário 2027 – PGA Tour", "https://www.pgatour.com/article/news/latest/2026/08/26/pga-tour-announces-2027-schedule-through-tour-championship")
for id_, nome, sigla, ini, fim, local in [
        ("masters", "The Masters", "Masters", "2027-04-08", "2027-04-11", "Augusta National, Geórgia (EUA)"),
        ("pga-championship", "PGA Championship", "PGA", "2027-05-20", "2027-05-23", "PGA Frisco, Texas (EUA)"),
        ("us-open-golfe", "US Open (golfe)", "US Open", "2027-06-17", "2027-06-20", "Pebble Beach, Califórnia (EUA)"),
        ("the-open", "The Open", "The Open", "2027-07-15", "2027-07-18", "Old Course, St Andrews (Escócia)")]:
    add(C(id_, nome, sigla, "precisao", "golfe", "Majors masculinos", "eua" if "EUA" in local else "europa", "media",
          "Um dos quatro majors do golfe masculino: quatro rodadas, de quinta a domingo.", f"{date.fromisoformat(ini):%d/%m} a {date.fromisoformat(fim):%d/%m/%Y}",
          ["ESPN e Disney+ (a confirmar para 2027)"], [f"Local: {local}"],
          [PGA, ("Majors 2027 – The Golf News Net", "https://thegolfnewsnet.com/ryan_ballengee/2026/05/16/future-golf-major-championship-venues-sites-dates-masters-us-open-british-open-pga-championship-101077/")]),
        [E("Torneio", "Rodadas 1 a 4", ini, fim, local=local), E("Rodada final", "Domingo", fim, local=local, tipo="playoff")])

# ---------------- Radicais ----------------
XG = ("Calendário XGL Winter 2027 – SnowBrains", "https://snowbrains.com/x-games-league-winter-season-2027-schedule/")
add(C("x-games", "X Games (XGL Winter)", "X Games", "radicais", "radicais", "Esportes de neve", "global", "media",
      "Esqui e snowboard: superpipe, slopestyle, big air e knuckle huck. Em 2027 vira liga por equipes com três etapas.", "29/01 a 11/04/2027",
      ["A confirmar para 2027"], ["Primeira temporada da X Games League de inverno", "Final em Ruka, na Finlândia"], [XG]),
    [E("X Games Aspen", "Etapa 1", "2027-01-29", "2027-01-31", local="Buttermilk, Aspen (EUA)"),
     E("X Games Calgary", "Etapa 2", "2027-02-19", "2027-02-21", local="WinSport, Calgary (Canadá)"),
     E("X Games Ruka", "Final da temporada", "2027-04-09", "2027-04-11", local="Ruka (Finlândia)", tipo="playoff")])
for id_, nome, sigla, sub, desc in [
        ("paraquedismo", "Mundiais FAI de paraquedismo", "Paraquedismo", "Paraquedismo", "Campeonatos mundiais da FAI em formação, precisão e freestyle."),
        ("wingsuit", "Mundial de wingsuit", "Wingsuit", "Paraquedismo", "Voo com roupa planadora: competições de velocidade, distância e acrobacia.")]:
    add(C(id_, nome, sigla, "radicais", "radicais", sub, "global", "nicho", desc, "A divulgar", ["A confirmar"],
          ["Calendário 2027 ainda não divulgado"], [("FAI – esportes aéreos", "https://www.fai.org")], "Calendário 2027 ainda não divulgado."), [])

# ---------------- eSports / simuladores ----------------
for id_, nome, sigla, sub, desc, font in [
        ("f1-sim-racing", "F1 Sim Racing World Championship", "F1 Sim", "Sim racing", "O mundial virtual da F1, com pilotos das equipes oficiais.", ("F1 Sim Racing 2027 – Box This Lap", "https://boxthislap.org/f1-sim-racing-2027-unannounced-record-growth/")),
        ("le-mans-virtual", "Le Mans Virtual / iRacing", "Le Mans Virtual", "Sim racing", "Endurance virtual: Le Mans Virtual e os eventos especiais do iRacing (24h de Daytona, Spa e outros).", ("iRacing 2027 – Traxion", "https://traxion.gg/iracing-2027-special-event-calendar/")),
        ("gran-turismo", "Gran Turismo World Series", "GT World Series", "Sim racing", "O mundial oficial de Gran Turismo, com etapas ao vivo pelo mundo.", ("GT World Series – GTPlanet", "https://www.gtplanet.net/?p=144723")),
        ("drone-racing", "Drone racing (FAI / MultiGP)", "Drone racing", "Drones", "Corridas de drones FPV: Copa do Mundo FAI e circuito MultiGP.", ("Drone sports – FAI", "https://fai.org/drone-sports"))]:
    add(C(id_, nome, sigla, "eletronicos", "esports", sub, "global", "nicho", desc, "A divulgar", ["YouTube e Twitch oficiais"],
          ["Calendário 2027 ainda não divulgado"], [font], "Calendário 2027 ainda não divulgado."), [])

# ---------------- Multiesportivos ----------------
add(C("pan-lima", "Jogos Pan-Americanos Lima 2027", "Pan 2027", "multi", "multiesportivos", "Jogos continentais", "america-sul", "alta",
      "20ª edição do Pan, com cerca de 7 mil atletas de 41 países em 36 a 38 esportes. Vale vaga para Los Angeles 2028 em várias modalidades.",
      "23/07 a 08/08/2027", ["A confirmar para 2027"], ["Lima recebe o Pan pela segunda vez", "Estreia do críquete no programa"],
      [("Pan 2027 – Times Brasil/CNBC", "https://timesbrasil.com.br/esportes/jogos-pan-americanos-de-2027-peru-prepara-edicao-historica-com-36-esportes-no-programa/")]),
    [E("Jogos Pan-Americanos", "Competições", "2027-07-23", "2027-08-08", local="Lima (Peru)"),
     E("Cerimônia de abertura", "Abertura", "2027-07-23", local="Lima (Peru)"),
     E("Cerimônia de encerramento", "Encerramento", "2027-08-08", local="Lima (Peru)", tipo="playoff")])
add(C("jogos-militares", "Jogos Mundiais Militares", "Mundiais Militares", "multi", "multiesportivos", "Jogos mundiais", "global", "nicho",
      "Jogos do Conselho Internacional do Esporte Militar (CISM), disputados a cada quatro anos.", "A divulgar", ["A confirmar"],
      ["Datas e sede de 2027 ainda não confirmadas"], [("CISM", "https://www.milsport.one")], "Calendário 2027 ainda não divulgado."), [])

esportes = [
    {"id": "futebol", "nome": "Futebol", "categoria": "bola", "icone": "⚽", "descricao": "Brasileirão, Copa do Brasil, Libertadores, Sul-Americana, Seleção, Champions League e as cinco grandes ligas europeias.",
     "subcategorias": ["Clubes – Brasil", "Clubes – América do Sul", "Ligas europeias", "Clubes – Europa", "Seleções"], "noticias": [], "busca_noticias": "Brasileirão OR Libertadores OR \"Seleção Brasileira\""},
    {"id": "tenis", "nome": "Tênis", "categoria": "raquete", "icone": "🎾", "descricao": "Os quatro Grand Slams.", "subcategorias": ["Grand Slams"], "noticias": [], "busca_noticias": "tênis Grand Slam"},
    {"id": "ciclismo", "nome": "Ciclismo de estrada", "categoria": "resistencia", "icone": "🚴", "descricao": "As três grandes voltas: Giro, Tour e Vuelta.", "subcategorias": ["Grandes voltas"], "noticias": [], "busca_noticias": "ciclismo Tour de France OR Giro OR Vuelta"},
    {"id": "golfe", "nome": "Golfe", "categoria": "precisao", "icone": "⛳", "descricao": "Os quatro majors masculinos.", "subcategorias": ["Majors masculinos"], "noticias": [], "busca_noticias": "golfe major Masters"},
    {"id": "radicais", "nome": "Esportes radicais", "categoria": "radicais", "icone": "🪂", "descricao": "X Games, paraquedismo e wingsuit.", "subcategorias": ["Esportes de neve", "Paraquedismo"], "noticias": [], "busca_noticias": "X Games OR paraquedismo OR wingsuit"},
    {"id": "esports", "nome": "eSports e simuladores", "categoria": "eletronicos", "icone": "🎮", "descricao": "Sim racing e corridas de drones.", "subcategorias": ["Sim racing", "Drones"], "noticias": [], "busca_noticias": "sim racing OR \"Gran Turismo World Series\" OR \"drone racing\""},
    {"id": "multiesportivos", "nome": "Multiesportivos", "categoria": "multi", "icone": "🏅", "descricao": "Pan-Americano de Lima 2027, Jogos Mundiais Militares e a contagem para Los Angeles 2028.",
     "subcategorias": ["Jogos continentais", "Jogos mundiais"], "noticias": [], "busca_noticias": "Pan-Americano Lima 2027 OR \"Los Angeles 2028\"",
     "contagem": {"titulo": "Jogos Olímpicos Los Angeles 2028", "data": "2028-07-14", "texto": "Cerimônia de abertura em 14/07/2028"}},
]


# ---------------- Jogos já definidos (Copa do Brasil 1ª fase e Champions rodadas 7-8) ----------------
import re
from datetime import datetime, timezone

def slug(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', t).strip('-').upper()

CDB_JOGOS = """5|19:30|União-TO|Sport Sinop-MT|Mirandão, Araguaína-TO|CBFTV
5|19:30|Capitão Poço-PA|Atlético-PI|Modelão, Castanhal-PA|CBFTV
5|19:30|Madureira-RJ|Serra-ES|Aniceto Moscoso, Rio de Janeiro-RJ*|SporTV;Premiere
5|19:30|Marcílio Dias-SC|Primavera-SP|Hercílio Luz, Itajaí-SC*|Disney+
5|21:30|Capivariano-SP|Bataguassu-MS|Carlos Colnaghi, Capivari-SP*|ESPN;Disney+
6|19:30|Vitória-ES|Porto-BA|Salvador Costa, Vitória-ES*|CBFTV
6|19:30|Rondoniense-RO|Rio Branco-AC|Cassolão, Rolim de Moura-RO*|ESPN;Disney+
6|19:30|Castanhal-PA|São José-AP|Modelão, Castanhal-PA|CBFTV
6|19:30|Icasa-CE|Decisão-PE|Mauro Sampaio, Juazeiro do Norte-CE|ESPN;Disney+
6|19:30|CSE-AL|Potiguar-RN|Juca Sampaio, Palmeira dos Índios-AL*|Disney+
6|19:30|Agro-GO|Baré-RR|Luiz Benedito, Ouvidor-GO*|CBFTV
6|19:30|Paraná-PR|Novo Hamburgo-RS|Vila Capanema, Curitiba-PR|SporTV;Premiere;GeTV (YouTube)
6|19:30|Jequié-BA|North-MG|Waldomiro Borges, Jequié-BA*|ESPN;Disney+
6|19:30|Naviraiense-MS|São Joseense-PR|Virotão, Naviraí-MS|CBFTV
6|21:30|Bangu-RJ|União São João-SP|Moça Bonita, Rio de Janeiro-RJ|ESPN;Disney+
7|19:30|Cametá-PA|Oratório-AP|Parque do Bacurau, Cametá-PA*|CBFTV
7|19:30|Sobradinho-DF|Anapolina-GO|Augustinho Lima, Sobradinho-DF*|ESPN;Disney+
7|19:30|URT-MG|Boavista-RJ|Arena DB, Patos de Minas-MG|SporTV;Premiere
7|21:30|Ji-Paraná-RO|Galvez-AC|Biancão, Ji-Paraná-RO|CBFTV
7|21:30|Luverdense-MT|Gurupi-TO|Passo das Emas, Lucas do Rio Verde-MT*|ESPN;Disney+"""

UCL_JOGOS = """19|18:45|Bodø/Glimt|Atlético de Madrid
19|18:45|Galatasaray|Feyenoord
19|21:00|AEK Atenas|Roma
19|21:00|Aston Villa|Borussia Dortmund
19|21:00|Inter de Milão|Liverpool
19|21:00|Porto|Slavia Praga
19|21:00|Lille|Slovan Bratislava
19|21:00|Real Madrid|LASK
19|21:00|Stuttgart|Club Brugge
20|18:45|Fenerbahçe|Villarreal
20|18:45|Sabah|Napoli
20|21:00|Como|Paris Saint-Germain
20|21:00|Manchester United|Bayern de Munique
20|21:00|RB Leipzig|Shakhtar Donetsk
20|21:00|Lens|Manchester City
20|21:00|Real Betis|Arsenal
20|21:00|Sporting|Barcelona
20|21:00|Viking|PSV
27|21:00|Arsenal|Sabah
27|21:00|Roma|Lille
27|21:00|Atlético de Madrid|Fenerbahçe
27|21:00|Borussia Dortmund|AEK Atenas
27|21:00|Club Brugge|Bodø/Glimt
27|21:00|Bayern de Munique|Real Betis
27|21:00|Barcelona|Como
27|21:00|Shakhtar Donetsk|Real Madrid
27|21:00|Feyenoord|RB Leipzig
27|21:00|LASK|Porto
27|21:00|Liverpool|Lens
27|21:00|Manchester City|Sporting
27|21:00|Paris Saint-Germain|Galatasaray
27|21:00|PSV|Stuttgart
27|21:00|Slavia Praga|Aston Villa
27|21:00|Napoli|Viking
27|21:00|Villarreal|Manchester United
27|21:00|Slovan Bratislava|Inter de Milão"""

def jogos_reais():
    cdb = next(c for c in comps if c['id'] == 'copa-do-brasil')
    ucl = next(c for c in comps if c['id'] == 'champions')
    # Copa do Brasil
    times = {}
    novos = []
    for n, l in enumerate(CDB_JOGOS.splitlines(), 1):
        d, hm, a, b, loc, tv = l.split('|')
        h, m = map(int, hm.split(':'))
        ini = datetime(2027, 1, int(d), h, m, tzinfo=timezone.utc) + timedelta(hours=3)
        ia, ib = slug(a), slug(b); times[ia] = a; times[ib] = b
        obs = 'Local sujeito a alteração.' if loc.endswith('*') else ''
        e = {"competicao": "copa-do-brasil", "etapa": n, "tipo": "jogo", "sessao": f"{a} x {b}", "evento": f"1ª fase · Jogo {n} (jogo único)",
             "local": loc.rstrip('*'), "inicio": ini.strftime('%Y-%m-%dT%H:%M:%SZ'), "fim": (ini + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ'),
             "horario_estimado": False, "times": [ia, ib], "tv": tv.split(';'), "uid": f"cdb-2027-f1-{ia.lower()}-{ib.lower()}"}
        if obs: e["obs"] = obs
        novos.append(e)
    resto = [e for e in eventos['copa-do-brasil'] if e['sessao'] != '1ª fase']
    eventos['copa-do-brasil'] = novos + resto
    cdb['times'] = [{"id": k, "nome": v} for k, v in sorted(times.items(), key=lambda x: x[1])]
    cdb['rotulo_times'] = 'clube'
    cdb['temporada'] = '05/01 a 05/12/2027'
    cdb['destaques'] = ["1ª fase de 5 a 7/01 com 20 jogos únicos (tabela da CBF)", "Clubes da Série A entram só na 5ª fase", "Final em jogo único em 05/12"]
    cdb['horarios'] = 'Horários oficiais da 1ª fase (CBF); demais fases entram quando forem sorteadas.'
    cdb['fontes'].append({"nome": "Tabela da 1ª fase – A Crítica (documento CBF de 16/12)", "url": "https://acritica.net/esportes/tabela-copa-do-brasil-2027-primeira-fase/"})
    cdb['onde_assistir'] = ["CBFTV (YouTube)", "ESPN e Disney+", "SporTV e Premiere", "GeTV (YouTube)", "TV Globo e Globoplay (fases finais)"]
    # Champions
    times = {}
    novos = []
    for n, l in enumerate(UCL_JOGOS.splitlines(), 1):
        d, hm, a, b = l.split('|')
        h, m = map(int, hm.split(':'))
        ini = datetime(2027, 1, int(d), h, m, tzinfo=timezone.utc) - timedelta(hours=1)  # CET = UTC+1
        ia, ib = slug(a), slug(b); times[ia] = a; times[ib] = b
        rod = 7 if int(d) < 27 else 8
        novos.append({"competicao": "champions", "etapa": n, "tipo": "jogo", "sessao": f"{a} x {b}", "evento": f"Fase de liga · Rodada {rod}" + (" (18 jogos simultâneos)" if rod == 8 else ""),
                      "local": "", "inicio": ini.strftime('%Y-%m-%dT%H:%M:%SZ'), "fim": (ini + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                      "horario_estimado": False, "times": [ia, ib], "uid": f"ucl-2027-r{rod}-{ia.lower()}-{ib.lower()}"})
    resto = [e for e in eventos['champions'] if not e['sessao'].startswith('Rodada')]
    eventos['champions'] = novos + resto
    ucl['times'] = [{"id": k, "nome": v} for k, v in sorted(times.items(), key=lambda x: x[1])]
    ucl['rotulo_times'] = 'time'
    ucl['horarios'] = 'Rodadas 7 e 8 com horários oficiais da UEFA (convertidos para Brasília); mata-mata com horários a definir.'
    ucl['fontes'].append({"nome": "Jogos da fase de liga – UEFA", "url": "https://www.uefa.com/uefachampionsleague/news/02a8-2174c9e9019d-f909a77bd77a-1000"})
    for i, e in enumerate(eventos['champions'], 1): e['etapa'] = i
    for i, e in enumerate(eventos['copa-do-brasil'], 1): e['etapa'] = i

jogos_reais()


def main():
    p = DATA / "competicoes.json"
    atuais = [c for c in json.loads(p.read_text(encoding="utf-8")) if c["id"] not in {c2["id"] for c2 in comps}]
    p.write_text(json.dumps(atuais + comps, ensure_ascii=False, indent=2), encoding="utf-8")
    for cid, evs in eventos.items():
        (DATA / "eventos" / f"{cid}.json").write_text(json.dumps(evs, ensure_ascii=False, indent=1), encoding="utf-8")
    pe = DATA / "esportes.json"
    esp = [s for s in json.loads(pe.read_text(encoding="utf-8")) if s["id"] not in {s2["id"] for s2 in esportes}]
    pe.write_text(json.dumps(esp + esportes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(comps), "competições,", sum(len(v) for v in eventos.values()), "eventos")


if __name__ == "__main__":
    main()
