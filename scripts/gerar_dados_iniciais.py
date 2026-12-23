"""Gera os JSON iniciais de eventos (F1 oficial FIA; Stock Car e NASCAR Brasil com horário estimado)."""
import json, pathlib
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRT = ZoneInfo("America/Sao_Paulo")
UTC = ZoneInfo("UTC")

def iso(dt): return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

TIPO = {"Corrida":"corrida","Corrida Principal":"corrida","Corridas":"corrida","Corrida Sprint":"sprint",
        "Classificação":"classificacao","Classificação Sprint":"classificacao"}

def ev(comp, etapa, nome, sessao, inicio_local, tz, dur_min, local, estimado, extra=None):
    st = inicio_local.replace(tzinfo=ZoneInfo(tz))
    d = {"competicao": comp, "etapa": etapa, "evento": nome, "sessao": sessao, "tipo": TIPO.get(sessao, "treino"),
         "inicio": iso(st), "fim": iso(st + timedelta(minutes=dur_min)),
         "local": local, "horario_estimado": estimado}
    if extra: d.update(extra)
    return d

# ---------- F1 (horários oficiais FIA, hora local) ----------
F1 = [
("GP do Bahrein","Sakhir","Asia/Bahrain","2027-03-14","15:00","19:00","18:00"),
("GP da Arábia Saudita","Jeddah","Asia/Riyadh","2027-03-21",None,"20:00","21:00"),
("GP da Austrália","Melbourne","Australia/Melbourne","2027-04-04","12:00","16:00","15:00"),
("GP do Japão","Suzuka","Asia/Tokyo","2027-04-11","11:00","15:00","15:00"),
("GP da China","Xangai","Asia/Shanghai","2027-04-18",None,"16:00","15:00"),
("GP de Miami","Miami","America/New_York","2027-05-02",None,"16:00","16:00"),
("GP do Canadá","Montreal","America/Toronto","2027-05-23","12:00","16:00","15:00"),
("GP de Mônaco","Monte Carlo","Europe/Monaco","2027-06-06","12:00","16:00","15:00"),
("GP de Portugal","Portimão","Europe/Lisbon","2027-06-20",None,"16:00","15:00"),
("GP da Grã-Bretanha","Silverstone","Europe/London","2027-07-04","12:00","16:00","15:00"),
("GP da Áustria","Spielberg","Europe/Vienna","2027-07-11",None,"16:00","15:00"),
("GP da Bélgica","Spa-Francorchamps","Europe/Brussels","2027-07-25",None,"16:00","15:00"),
("GP da Hungria","Hungaroring","Europe/Budapest","2027-08-01",None,"16:00","15:00"),
("GP da Itália","Monza","Europe/Rome","2027-09-05","12:00","16:00","15:00"),
("GP da Espanha","Madri","Europe/Madrid","2027-09-12",None,"16:00","15:00"),
("GP do Azerbaijão","Baku","Asia/Baku","2027-09-26",None,"16:00","15:00"),
("GP da Turquia","Istambul","Europe/Istanbul","2027-10-03",None,"16:00","15:00"),
("GP de Singapura","Marina Bay","Asia/Singapore","2027-10-10",None,"21:00","20:00"),
("GP dos Estados Unidos","Austin","America/Chicago","2027-10-24",None,"16:00","15:00"),
("GP da Cidade do México","Hermanos Rodríguez","America/Mexico_City","2027-10-31",None,"15:00","14:00"),
("GP de São Paulo","Interlagos, São Paulo","America/Sao_Paulo","2027-11-07","11:00","15:00","14:00"),
("GP de Las Vegas","Las Vegas Strip","America/Los_Angeles","2027-11-20",None,"20:00","20:00"),
("GP do Catar","Lusail","Asia/Qatar","2027-12-05","17:00","21:00","19:00"),
("GP de Abu Dhabi","Yas Marina","Asia/Dubai","2027-12-12","14:00","18:00","17:00"),
]
def at(d, hm):
    h, m = map(int, hm.split(":")); return datetime(d.year, d.month, d.day, h, m)
f1 = []
for i, (n, loc, tz, rd, s, q, r) in enumerate(F1, 1):
    d = date.fromisoformat(rd); sab = d - timedelta(days=1)
    if s: f1.append(ev("f1", i, n, "Corrida Sprint", at(sab, s), tz, 60, loc, False))
    f1.append(ev("f1", i, n, "Classificação", at(sab, q), tz, 60, loc, False))
    f1.append(ev("f1", i, n, "Corrida", at(d, r), tz, 120, loc, False))
# Treinos livres e classificação sprint: horários oficiais (conferidos com a tabela da FIA)
f1 += json.loads((ROOT / "data" / "referencia" / "f1_treinos_2027.json").read_text(encoding="utf-8"))
f1.sort(key=lambda e: e["inicio"])

# ---------- Stock Car Pro Series 2027 (datas oficiais; horários estimados pelo padrão Band 2026) ----------
SC = [
("Chapecó (SC)","Autódromo Internacional de Chapecó","2027-03-06"),
("Interlagos (SP)","Autódromo José Carlos Pace","2027-04-03"),
("Brasília (DF)","Autódromo Internacional Nelson Piquet","2027-04-24"),
("Goiânia (GO)","Autódromo Internacional Ayrton Senna","2027-05-08"),
("Cuiabá (MT)","Autódromo Internacional de Mato Grosso","2027-05-22"),
("Mogi Guaçu (SP)","Autódromo Velocitta","2027-06-19"),
("Cascavel (PR)","Autódromo Zilmar Beux","2027-07-17"),
("Goiânia (GO)","Autódromo Internacional Ayrton Senna","2027-08-14"),
("Santa Cruz do Sul (RS)","Autódromo de Santa Cruz do Sul","2027-09-25"),
("Curvelo (MG)","Circuito dos Cristais","2027-10-23"),
("Nova Santa Rita (RS)","Velopark","2027-11-20"),
("Interlagos (SP) – Super Final","Autódromo José Carlos Pace","2027-12-04"),
]
sc = []
for i, (cid, aut, sab) in enumerate(SC, 1):
    s = date.fromisoformat(sab); dom = s + timedelta(days=1)
    nome = f"Etapa {cid}"
    sc.append(ev("stock-car", i, nome, "Classificação", at(s, "08:45"), "America/Sao_Paulo", 45, aut, True))
    sc.append(ev("stock-car", i, nome, "Corrida Sprint", at(s, "12:40"), "America/Sao_Paulo", 45, aut, True))
    sc.append(ev("stock-car", i, nome, "Corrida Principal", at(dom, "12:15"), "America/Sao_Paulo", 70, aut, True))

# ---------- NASCAR Brasil 2027 (datas oficiais; horários estimados) ----------
NB = [
("Santa Cruz do Sul (RS)","Autódromo de Santa Cruz do Sul","Opening","2027-03-14","10:00",300),
("Cascavel (PR)","Autódromo Zilmar Beux","Sunset Race","2027-04-11","15:00",210),
("Chapecó (SC)","Anel externo do Autódromo de Chapecó","Estreia no anel externo","2027-05-16","10:00",300),
("Interlagos (SP)","Autódromo José Carlos Pace","","2027-06-06","10:00",300),
("Cuiabá (MT)","Oval do Autódromo de Mato Grosso","Night Challenge","2027-07-04","17:00",120),
("Mogi Guaçu (SP)","Autódromo Velocitta","","2027-08-01","10:00",300),
("Curvelo (MG)","Oval do Circuito dos Cristais","","2027-09-19","10:00",300),
("Londrina (PR)","Autódromo de Londrina","","2027-10-24","10:00",300),
("Goiânia (GO) – Final","Autódromo Internacional Ayrton Senna","","2027-12-12","10:00",300),
]
nb = []
for i, (cid, aut, apelido, dia, hm, dur) in enumerate(NB, 1):
    nome = f"Etapa {cid}" + (f" – {apelido}" if apelido else "")
    nb.append(ev("nascar-brasil", i, nome, "Corridas", at(date.fromisoformat(dia), hm), "America/Sao_Paulo", dur, aut, True))

for nome, lista in [("f1", f1), ("stock-car", sc), ("nascar-brasil", nb)]:
    (ROOT / "data" / "eventos").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "eventos" / f"{nome}.json").write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding="utf-8")
    print(nome, len(lista))
