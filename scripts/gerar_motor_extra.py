"""Gera os eventos 2027 das demais categorias de automobilismo.

Regras:
- Horário oficial conhecido -> evento com hora (horario_estimado False).
- Padrão de horário conhecido mas não confirmado -> evento com hora e horario_estimado True.
- Sem horário divulgado -> evento de dia inteiro (dia_inteiro True), "horário a confirmar".
"""
import json, pathlib
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "eventos"
UTC = ZoneInfo("UTC")
TIPO = {"Corrida": "corrida", "Corrida 1": "corrida", "Corrida 2": "corrida", "Corridas": "corrida",
        "Corrida principal": "corrida", "Corrida Sprint": "sprint", "Classificação": "classificacao",
        "Classificação Sprint": "classificacao", "Duels (classificação)": "classificacao",
        "Treinos e qualificação": "treino", "Rali": "corrida", "Corrida de 24 horas": "corrida",
        "Corrida exibição": "corrida"}


def d(s):
    return date.fromisoformat(s)


def dia(comp, etapa, evento, sessao, ini, fim=None, local="", obs=None):
    """Evento de dia inteiro. fim = último dia (inclusive)."""
    fim = fim or ini
    e = {"competicao": comp, "etapa": etapa, "evento": evento, "sessao": sessao, "tipo": TIPO[sessao],
         "inicio": ini.isoformat(), "fim": (fim + timedelta(days=1)).isoformat(), "dia_inteiro": True,
         "local": local, "horario_estimado": True}
    if obs:
        e["obs"] = obs
    return e


def hora(comp, etapa, evento, sessao, dia_, hm, tz, dur, local, estimado=True):
    h, m = map(int, hm.split(":"))
    st = datetime(dia_.year, dia_.month, dia_.day, h, m, tzinfo=ZoneInfo(tz))
    f = lambda x: x.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"competicao": comp, "etapa": etapa, "evento": evento, "sessao": sessao, "tipo": TIPO[sessao],
            "inicio": f(st), "fim": f(st + timedelta(minutes=dur)), "local": local, "horario_estimado": estimado}


ev = {}

# ---------------- F2 (14 etapas; sprint sáb., principal dom.) ----------------
F2 = [("GP do Bahrein", "Sakhir", "2027-03-14"), ("GP da Arábia Saudita", "Jeddah", "2027-03-21"),
      ("GP da Austrália", "Melbourne", "2027-04-04"), ("GP do Canadá", "Montreal", "2027-05-23"),
      ("GP de Mônaco", "Monte Carlo", "2027-06-06"), ("GP da Grã-Bretanha", "Silverstone", "2027-07-04"),
      ("GP da Áustria", "Spielberg", "2027-07-11"), ("GP da Itália", "Monza", "2027-09-05"),
      ("GP da Espanha", "Madri", "2027-09-12"), ("GP do Azerbaijão", "Baku", "2027-09-26"),
      ("GP da Turquia", "Istambul", "2027-10-03"), ("GP da Cidade do México", "Cidade do México", "2027-10-31"),
      ("GP do Catar", "Lusail", "2027-12-05"), ("GP de Abu Dhabi", "Yas Marina", "2027-12-12")]
ev["f2"] = []
for i, (n, loc, dom) in enumerate(F2, 1):
    ev["f2"] += [dia("f2", i, n, "Corrida Sprint", d(dom) - timedelta(1), local=loc),
                 dia("f2", i, n, "Corrida principal", d(dom), local=loc)]

# ---------------- F1 Academy (7 etapas; 2 corridas) ----------------
F1A = [("GP da Arábia Saudita", "Jeddah", "2027-03-21"), ("GP da China", "Xangai", "2027-04-18"),
       ("GP do Canadá", "Montreal", "2027-05-23"), ("GP da Grã-Bretanha", "Silverstone", "2027-07-04"),
       ("GP da Hungria", "Hungaroring", "2027-08-01"), ("GP dos Estados Unidos", "Austin", "2027-10-24"),
       ("GP de Las Vegas", "Las Vegas", "2027-11-20")]
ev["f1-academy"] = []
for i, (n, loc, ult) in enumerate(F1A, 1):
    ev["f1-academy"] += [dia("f1-academy", i, n, "Corrida 1", d(ult) - timedelta(1), local=loc),
                         dia("f1-academy", i, n, "Corrida 2", d(ult), local=loc)]

# ---------------- IndyCar (18 corridas) ----------------
INDY = [("2027-03-07", "GP de St. Petersburg", "St. Petersburg (EUA)"), ("2027-03-13", "Phoenix", "Phoenix Raceway (EUA)"),
        ("2027-03-21", "GP de Arlington", "Arlington (EUA)"), ("2027-04-04", "Alabama", "Barber Motorsports Park (EUA)"),
        ("2027-04-18", "GP de Long Beach", "Long Beach (EUA)"), ("2027-05-08", "Kansas", "Kansas Speedway (EUA)"),
        ("2027-05-15", "Sonsio GP (misto de Indianápolis)", "Indianápolis (EUA)"),
        ("2027-05-30", "111ª 500 Milhas de Indianápolis", "Indianapolis Motor Speedway (EUA)"),
        ("2027-06-06", "GP de Detroit", "Detroit (EUA)"), ("2027-06-13", "Illinois", "World Wide Technology Raceway (EUA)"),
        ("2027-06-27", "Road America", "Elkhart Lake (EUA)"), ("2027-07-04", "Mid-Ohio", "Lexington (EUA)"),
        ("2027-07-18", "Barcelona", "Circuit de Barcelona-Catalunya (Espanha)"), ("2027-08-01", "GP de Portland", "Portland (EUA)"),
        ("2027-08-15", "Markham", "Markham (Canadá)"), ("2027-08-28", "Milwaukee – corrida 1", "Milwaukee Mile (EUA)"),
        ("2027-08-29", "Milwaukee – corrida 2", "Milwaukee Mile (EUA)"), ("2027-09-05", "Laguna Seca – final", "Monterey (EUA)")]
ev["indycar"] = [dia("indycar", i, n, "Corrida", d(x), local=l) for i, (x, n, l) in enumerate(INDY, 1)]

# ---------------- MotoGP (22 etapas; padrão de horários 2027, hora local) ----------------
MGP = [("GP da Tailândia", "Buriram", "Asia/Bangkok", "2027-03-07"), ("GP do Catar", "Lusail", "Asia/Qatar", "2027-03-14"),
       ("GP do Brasil", "Goiânia", "America/Sao_Paulo", "2027-04-04"), ("GP da Argentina", "Buenos Aires", "America/Argentina/Buenos_Aires", "2027-04-11"),
       ("GP das Américas", "Austin", "America/Chicago", "2027-04-25"), ("GP da Espanha", "Jerez", "Europe/Madrid", "2027-05-09"),
       ("GP da França", "Le Mans", "Europe/Paris", "2027-05-16"), ("GP da Itália", "Mugello", "Europe/Rome", "2027-05-30"),
       ("GP da Catalunha", "Barcelona", "Europe/Madrid", "2027-06-13"), ("GP da Holanda", "Assen", "Europe/Amsterdam", "2027-06-27"),
       ("GP da Alemanha", "Sachsenring", "Europe/Berlin", "2027-07-11"), ("GP da Tchéquia", "Brno", "Europe/Prague", "2027-07-18"),
       ("GP da Grã-Bretanha", "Silverstone", "Europe/London", "2027-08-15"), ("GP da Áustria", "Spielberg", "Europe/Vienna", "2027-08-29"),
       ("GP de San Marino", "Misano", "Europe/Rome", "2027-09-12"), ("GP de Aragão", "MotorLand Aragón", "Europe/Madrid", "2027-09-19"),
       ("GP de Portugal", "Portimão", "Europe/Lisbon", "2027-10-03"), ("GP do Japão", "Motegi", "Asia/Tokyo", "2027-10-17"),
       ("GP da Malásia", "Sepang", "Asia/Kuala_Lumpur", "2027-10-24"), ("GP da Indonésia", "Mandalika", "Asia/Makassar", "2027-10-31"),
       ("GP da Austrália", "Adelaide", "Australia/Adelaide", "2027-11-14"), ("GP de Valência", "Valência", "Europe/Madrid", "2027-11-28")]
ev["motogp"] = []
for i, (n, loc, tz, dom) in enumerate(MGP, 1):
    D = d(dom); sab = D - timedelta(1); sex = D - timedelta(2)
    if tz == "Asia/Qatar":  # corrida noturna: horários diferentes do padrão
        ev["motogp"] += [dia("motogp", i, n, "Corrida Sprint", sab, local=loc), dia("motogp", i, n, "Corrida", D, local=loc)]
        continue
    oficial = n == "GP do Brasil"
    ev["motogp"] += [hora("motogp", i, n, "Classificação Sprint", sex, "16:00", tz, 30, loc),
                     hora("motogp", i, n, "Classificação", sab, "12:00", tz, 30, loc),
                     hora("motogp", i, n, "Corrida Sprint", sab, "16:00", tz, 45, loc, estimado=not oficial),
                     hora("motogp", i, n, "Corrida", D, "15:00", tz, 60, loc, estimado=not oficial)]

# ---------------- Isle of Man TT ----------------
IOM = "Snaefell Mountain Course, Ilha de Man"
ev["isle-of-man-tt"] = [
    dia("isle-of-man-tt", 1, "Semana de treinos/qualificação", "Treinos e qualificação", d("2027-05-31"), d("2027-06-04"), IOM),
    dia("isle-of-man-tt", 2, "Superbike TT (6 voltas)", "Corrida", d("2027-06-05"), local=IOM),
    dia("isle-of-man-tt", 3, "Supersport TT – corrida 1", "Corrida", d("2027-06-06"), local=IOM),
    dia("isle-of-man-tt", 4, "Superstock TT + Sidecar TT 1", "Corrida", d("2027-06-08"), local=IOM),
    dia("isle-of-man-tt", 5, "Supersport TT 2 + Sportbike TT 1", "Corrida", d("2027-06-09"), local=IOM),
    dia("isle-of-man-tt", 6, "100º Senior TT", "Corrida", d("2027-06-11"), local=IOM),
    dia("isle-of-man-tt", 7, "Sidecar TT 2 + Sportbike TT 2", "Corrida", d("2027-06-12"), local=IOM),
]

# ---------------- NASCAR Cup Series ----------------
NC = [("2027-02-13", "Clash at Daytona (exibição)", "Daytona", "Corrida exibição"),
      ("2027-02-17", "Daytona 500 – classificação", "Daytona", "Classificação"),
      ("2027-02-18", "Duels at Daytona", "Daytona", "Duels (classificação)"),
      ("2027-02-21", "Daytona 500", "Daytona", "Corrida"), ("2027-02-28", "EchoPark Speedway", "Atlanta", "Corrida"),
      ("2027-03-07", "Circuit of the Americas", "Austin", "Corrida"), ("2027-03-14", "Phoenix Raceway", "Phoenix", "Corrida"),
      ("2027-03-21", "Las Vegas Motor Speedway", "Las Vegas", "Corrida"), ("2027-04-04", "Darlington Raceway", "Darlington", "Corrida"),
      ("2027-04-11", "Bristol Motor Speedway", "Bristol", "Corrida"), ("2027-04-18", "Martinsville Speedway", "Martinsville", "Corrida"),
      ("2027-04-25", "Talladega Superspeedway", "Talladega", "Corrida"), ("2027-05-02", "Texas Motor Speedway", "Fort Worth", "Corrida"),
      ("2027-05-09", "Kansas Speedway", "Kansas City", "Corrida"), ("2027-05-16", "Dover Motor Speedway", "Dover", "Corrida"),
      ("2027-05-23", "All-Star Race – North Wilkesboro (exibição)", "North Wilkesboro", "Corrida exibição"),
      ("2027-05-30", "Charlotte Motor Speedway (Coca-Cola 600)", "Charlotte", "Corrida"),
      ("2027-06-06", "Nashville Superspeedway", "Nashville", "Corrida"), ("2027-06-13", "Pocono Raceway", "Pocono", "Corrida"),
      ("2027-06-20", "Michigan International Speedway", "Michigan", "Corrida"), ("2027-06-27", "Chicagoland Speedway", "Joliet", "Corrida"),
      ("2027-07-04", "Iowa Speedway", "Newton", "Corrida"), ("2027-07-11", "Sonoma Raceway", "Sonoma", "Corrida"),
      ("2027-07-18", "EchoPark Speedway", "Atlanta", "Corrida"), ("2027-07-25", "Indianapolis Motor Speedway", "Indianápolis", "Corrida"),
      ("2027-08-01", "San Diego (Naval Base Coronado)", "San Diego", "Corrida"), ("2027-08-14", "Bristol – Night Race", "Bristol", "Corrida"),
      ("2027-08-22", "World Wide Technology Raceway", "Madison", "Corrida"), ("2027-08-28", "Daytona – Coke Zero Sugar 400", "Daytona", "Corrida"),
      ("2027-09-05", "Darlington – Southern 500 (fim da temporada regular)", "Darlington", "Corrida"),
      ("2027-09-11", "Richmond Raceway (Chase)", "Richmond", "Corrida"), ("2027-09-19", "Watkins Glen (Chase)", "Watkins Glen", "Corrida"),
      ("2027-09-26", "New Hampshire (Chase)", "Loudon", "Corrida"), ("2027-10-03", "Kansas (Chase)", "Kansas City", "Corrida"),
      ("2027-10-10", "Las Vegas (Chase)", "Las Vegas", "Corrida"), ("2027-10-17", "Charlotte (Chase)", "Charlotte", "Corrida"),
      ("2027-10-24", "Phoenix (Chase)", "Phoenix", "Corrida"), ("2027-10-31", "Talladega (Chase)", "Talladega", "Corrida"),
      ("2027-11-07", "Martinsville (Chase)", "Martinsville", "Corrida"),
      ("2027-11-14", "Homestead-Miami – Final do campeonato", "Homestead", "Corrida")]
ev["nascar-cup"] = [dia("nascar-cup", i, n, s, d(x), local=l + " (EUA)") for i, (x, n, l, s) in enumerate(NC, 1)]

# ---------------- DTM (8 rodadas duplas) ----------------
DTM = [("Red Bull Ring", "Spielberg (Áustria)", "2027-04-25"), ("Oschersleben", "Oschersleben (Alemanha)", "2027-05-09"),
       ("Lausitzring", "Klettwitz (Alemanha)", "2027-06-20"), ("Norisring", "Nuremberg (Alemanha)", "2027-07-04"),
       ("Zandvoort", "Zandvoort (Holanda)", "2027-08-08"), ("Nürburgring", "Nürburg (Alemanha)", "2027-08-22"),
       ("Sachsenring", "Hohenstein-Ernstthal (Alemanha)", "2027-09-26"), ("Hockenheimring – final", "Hockenheim (Alemanha)", "2027-10-10")]
ev["dtm"] = []
for i, (n, loc, dom) in enumerate(DTM, 1):
    ev["dtm"] += [dia("dtm", i, n, "Corrida 1", d(dom) - timedelta(1), local=loc), dia("dtm", i, n, "Corrida 2", d(dom), local=loc)]

# ---------------- WEC ----------------
WEC = [("Qatar 1812 km", "Lusail (Catar)", "2027-03-27", None), ("6 Horas de Ímola", "Ímola (Itália)", "2027-04-11", None),
       ("6 Horas de Silverstone", "Silverstone (Reino Unido)", "2027-04-25", None),
       ("6 Horas de Spa-Francorchamps", "Spa (Bélgica)", "2027-05-15", None),
       ("95ª 24 Horas de Le Mans", "Le Mans (França)", "2027-06-12", "2027-06-13"),
       ("6 Horas de São Paulo", "Interlagos, São Paulo", "2027-07-11", None),
       ("Lone Star Le Mans", "Austin (EUA)", "2027-09-12", None), ("6 Horas de Fuji", "Fuji (Japão)", "2027-09-26", None),
       ("8 Horas do Bahrein – final", "Sakhir (Bahrein)", "2027-11-06", None)]
ev["wec"] = [dia("wec", i, n, "Corrida de 24 horas" if f else "Corrida", d(x), d(f) if f else None, l)
             for i, (n, l, x, f) in enumerate(WEC, 1)]

# ---------------- IMSA ----------------
IMSA = [("65ª Rolex 24 de Daytona", "Daytona (EUA)", "2027-01-30", "2027-01-31"),
        ("75ª 12 Horas de Sebring", "Sebring (EUA)", "2027-03-20", None), ("Long Beach", "Long Beach (EUA)", "2027-04-17", None),
        ("Laguna Seca", "Monterey (EUA)", "2027-05-02", None), ("Detroit", "Detroit (EUA)", "2027-06-05", None),
        ("6 Horas de Watkins Glen", "Watkins Glen (EUA)", "2027-06-27", None), ("Canadian Tire Motorsport Park", "Bowmanville (Canadá)", "2027-07-11", None),
        ("Road America", "Elkhart Lake (EUA)", "2027-08-01", None), ("Virginia International Raceway", "Alton (EUA)", "2027-08-22", None),
        ("Indianápolis", "Indianápolis (EUA)", "2027-09-19", None), ("30º Petit Le Mans – final", "Road Atlanta (EUA)", "2027-10-09", None)]
ev["imsa"] = [dia("imsa", i, n, "Corrida de 24 horas" if f else "Corrida", d(x), d(f) if f else None, l)
              for i, (n, l, x, f) in enumerate(IMSA, 1)]

# ---------------- GT World Challenge Europe ----------------
GTW = [("Paul Ricard (Endurance)", "Le Castellet (França)", "2027-04-17", None), ("Brands Hatch (Sprint)", "Brands Hatch (Reino Unido)", "2027-05-02", None),
       ("Ímola (Endurance)", "Ímola (Itália)", "2027-05-23", None), ("CrowdStrike 24 Horas de Spa", "Spa (Bélgica)", "2027-06-26", "2027-06-27"),
       ("Misano (Sprint)", "Misano (Itália)", "2027-07-18", None), ("Magny-Cours (Sprint)", "Magny-Cours (França)", "2027-08-01", None),
       ("Nürburgring (Endurance)", "Nürburg (Alemanha)", "2027-08-29", None), ("Zandvoort (Sprint)", "Zandvoort (Holanda)", "2027-09-19", None),
       ("Hungaroring (Sprint)", "Budapeste (Hungria)", "2027-10-03", None), ("Barcelona (Endurance) – final", "Barcelona (Espanha)", "2027-10-24", None)]
ev["gtwc-europe"] = [dia("gtwc-europe", i, n, "Corrida de 24 horas" if f else "Corrida", d(x), d(f) if f else None, l)
                     for i, (n, l, x, f) in enumerate(GTW, 1)]

# ---------------- 24h Nürburgring ----------------
ev["24h-nurburgring"] = [dia("24h-nurburgring", 1, "ADAC RAVENOL 24h Nürburgring (centenário da pista)", "Corrida de 24 horas",
                             d("2027-05-29"), d("2027-05-30"), "Nordschleife, Nürburg (Alemanha)")]

# ---------------- Porsche Supercup ----------------
PSC = [("GP de Mônaco", "Monte Carlo", "2027-06-06"), ("GP de Portugal", "Portimão", "2027-06-20"), ("GP da Áustria", "Spielberg", "2027-07-11"),
       ("GP da Bélgica", "Spa-Francorchamps", "2027-07-25"), ("GP da Hungria", "Hungaroring", "2027-08-01"), ("GP da Itália", "Monza", "2027-09-05"),
       ("GP da Espanha", "Madri", "2027-09-12"), ("GP da Turquia", "Istambul", "2027-10-03")]
ev["porsche-supercup"] = [dia("porsche-supercup", i, n, "Corrida", d(x), local=l) for i, (n, l, x) in enumerate(PSC, 1)]

# ---------------- WRC (ralis de quinta a domingo) ----------------
WRC = [("Rallye Monte-Carlo", "Mônaco/França", "2027-01-21", "2027-01-24"), ("Rally Sweden", "Suécia", "2027-02-18", "2027-02-21"),
       ("Safari Rally Kenya", "Quênia", "2027-03-18", "2027-03-21"), ("Croatia Rally", "Croácia", "2027-04-08", "2027-04-11"),
       ("Rally Islas Canarias", "Espanha", "2027-05-06", "2027-05-09"), ("Rally Japan", "Japão", "2027-06-03", "2027-06-06"),
       ("Acropolis Rally", "Grécia", "2027-06-24", "2027-06-27"), ("Rally d'Italia (Roma)", "Itália", "2027-07-08", "2027-07-11"),
       ("Rally Estonia", "Estônia", "2027-07-22", "2027-07-25"), ("Rally Finland", "Finlândia", "2027-07-29", "2027-08-01"),
       ("Rally US", "EUA", "2027-08-26", "2027-08-29"), ("Rally Scotland", "Reino Unido", "2027-09-30", "2027-10-03"),
       ("Rally del Paraguay", "Paraguai", "2027-10-21", "2027-10-24"), ("Rally Chile Biobío", "Chile", "2027-11-04", "2027-11-07"),
       ("Rally Saudi Arabia – final", "Arábia Saudita", "2027-11-25", "2027-11-28")]
ev["wrc"] = [dia("wrc", i, n, "Rali", d(a), d(b), l) for i, (n, l, a, b) in enumerate(WRC, 1)]

# ---------------- Dakar ----------------
ev["dakar"] = [dia("dakar", 1, "49º Rally Dakar – Loulé (Portugal) a Marrakech (Marrocos)", "Rali",
                   d("2027-01-09"), d("2027-01-23"), "Portugal e Marrocos")]

# ---------------- Copa Truck ----------------
CT = [("Santa Cruz do Sul (RS)", "2027-03-14"), ("Cascavel (PR)", "2027-04-11"), ("Chapecó (SC)", "2027-05-16"),
      ("Interlagos (SP)", "2027-06-06"), ("Cuiabá (MT)", "2027-07-04"), ("Tarumã, Viamão (RS)", "2027-08-22"),
      ("Curvelo (MG)", "2027-09-19"), ("Londrina (PR) – a confirmar", "2027-10-24"), ("Goiânia (GO) – Grande Final", "2027-12-12")]
ev["copa-truck"] = [dia("copa-truck", i, "Etapa " + n, "Corridas", d(x), local=n.split(" – ")[0]) for i, (n, x) in enumerate(CT, 1)]

# ---------------- Categorias ainda sem calendário 2027 ----------------
for c in ["f4-brasil", "porsche-cup-brasil", "sertoes", "air-race-x"]:
    ev[c] = []

for k, v in ev.items():
    (OUT / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    print(k, len(v))
