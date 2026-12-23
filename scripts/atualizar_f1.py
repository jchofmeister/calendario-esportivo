"""Atualiza o calendário e a classificação da F1 pela API Jolpica (sucessora do Ergast).

Roda no GitHub Actions. Só sobrescreve os dados se a API responder com a temporada completa,
para nunca apagar o calendário por causa de uma falha temporária.
"""
import json, pathlib, sys, urllib.request
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANO = 2027
API = "https://api.jolpi.ca/ergast/f1"

NOMES = {"Bahrain":"GP do Bahrein","Saudi Arabian":"GP da Arábia Saudita","Australian":"GP da Austrália","Japanese":"GP do Japão",
 "Chinese":"GP da China","Miami":"GP de Miami","Canadian":"GP do Canadá","Monaco":"GP de Mônaco","Portuguese":"GP de Portugal",
 "British":"GP da Grã-Bretanha","Austrian":"GP da Áustria","Belgian":"GP da Bélgica","Hungarian":"GP da Hungria","Italian":"GP da Itália",
 "Spanish":"GP da Espanha","Azerbaijan":"GP do Azerbaijão","Turkish":"GP da Turquia","Singapore":"GP de Singapura",
 "United States":"GP dos Estados Unidos","Mexico City":"GP da Cidade do México","São Paulo":"GP de São Paulo",
 "Las Vegas":"GP de Las Vegas","Qatar":"GP do Catar","Abu Dhabi":"GP de Abu Dhabi"}

def get(path):
    with urllib.request.urlopen(f"{API}/{path}", timeout=30) as r:
        return json.load(r)["MRData"]

def iso(d, t):
    return f"{d}T{t[:8]}Z" if t else None

def fim(inicio, minutos):
    return (datetime.strptime(inicio, "%Y-%m-%dT%H:%M:%SZ") + timedelta(minutes=minutos)).strftime("%Y-%m-%dT%H:%M:%SZ")

def calendario():
    races = get(f"{ANO}.json?limit=100")["RaceTable"]["Races"]
    if len(races) < 20:
        print("Calendário incompleto na API; mantendo dados atuais."); return
    atual = {(e["etapa"], e["sessao"]): e for e in json.loads((ROOT/"data/eventos/f1.json").read_text(encoding="utf-8"))}
    novos = []
    for r in races:
        n = int(r["round"]); nome = NOMES.get(r["raceName"].replace(" Grand Prix",""), r["raceName"])
        local = r["Circuit"]["Location"]["locality"]
        sess = []
        for chave, rot, tipo, dur in [("FirstPractice","Treino Livre 1","treino",60),("SecondPractice","Treino Livre 2","treino",60),
                                      ("ThirdPractice","Treino Livre 3","treino",60),("SprintQualifying","Classificação Sprint","classificacao",45),
                                      ("SprintShootout","Classificação Sprint","classificacao",45),("Sprint","Corrida Sprint","sprint",60),
                                      ("Qualifying","Classificação","classificacao",60)]:
            if chave in r and not any(x[0] == rot for x in sess): sess.append((rot, r[chave], dur, tipo))
        sess.append(("Corrida", {"date": r["date"], "time": r.get("time")}, 120, "corrida"))
        for nome_s, s, dur, tipo in sess:
            ini = iso(s["date"], s.get("time"))
            if not ini: continue
            antigo = atual.get((n, nome_s), {})
            novos.append({"competicao":"f1","etapa":n,"evento":nome,"sessao":nome_s,"tipo":tipo,"inicio":ini,"fim":fim(ini,dur),
                          "local":antigo.get("local", local),"horario_estimado":False})
    if sum(1 for e in novos if e["tipo"] == "treino") < 30:
        print("API sem treinos completos; mantendo dados atuais."); return
    novos.sort(key=lambda e: e["inicio"])
    (ROOT/"data/eventos/f1.json").write_text(json.dumps(novos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"F1: {len(novos)} sessões atualizadas")

def classificacao():
    comps = json.loads((ROOT/"data/competicoes.json").read_text(encoding="utf-8"))
    f1 = next(c for c in comps if c["id"]=="f1")
    try:
        ds = get(f"{ANO}/driverstandings.json")["StandingsTable"]["StandingsLists"]
        cs = get(f"{ANO}/constructorstandings.json")["StandingsTable"]["StandingsLists"]
    except Exception as e:
        print("Sem classificação:", e); return
    if not ds: print("Temporada ainda sem classificação."); return
    rodada = ds[0]["round"]
    piloto = [[int(x["position"]), f'{x["Driver"]["givenName"]} {x["Driver"]["familyName"]}', float(x["points"])] for x in ds[0]["DriverStandings"]]
    equipe = [[int(x["position"]), x["Constructor"]["name"], float(x["points"])] for x in cs[0]["ConstructorStandings"]] if cs else []
    tab = [t for t in f1["tabelas"] if "2027" not in t["titulo"]]
    novas = [{"titulo":f"Classificação 2027 – pilotos (após etapa {rodada})","colunas":["Pos","Piloto","Pts"],"linhas":[[p,n,int(v) if v.is_integer() else v] for p,n,v in piloto]}]
    if equipe: novas.append({"titulo":f"Classificação 2027 – construtores (após etapa {rodada})","colunas":["Pos","Equipe","Pts"],"linhas":[[p,n,int(v) if v.is_integer() else v] for p,n,v in equipe]})
    f1["tabelas"] = novas + tab
    (ROOT/"data/competicoes.json").write_text(json.dumps(comps, ensure_ascii=False, indent=2), encoding="utf-8")
    print("F1: classificação atualizada até a etapa", rodada)

if __name__ == "__main__":
    try:
        calendario(); classificacao()
    except Exception as e:
        print("Falha ao consultar a API (dados mantidos):", e); sys.exit(0)
