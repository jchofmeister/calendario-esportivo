"""Grandes eventos: Copa do Mundo Feminina 2027 e Finais da NBA (data estimada).

Rodar depois dos outros geradores. É idempotente.
A lista dos grandes eventos fica em data/grandes.json (competição, texto a buscar, título).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def main():
    # Copa do Mundo Feminina 2027 (FIFA): 24/06 a 25/07, abertura e final no Maracanã
    comps = json.loads((DATA / "competicoes.json").read_text(encoding="utf-8"))
    comps = [c for c in comps if c["id"] != "copa-feminina"]
    comps.append({
        "id": "copa-feminina", "nome": "Copa do Mundo Feminina 2027", "sigla": "Copa Feminina", "tipo": "bola", "esporte": "futebol",
        "subtipo": "Seleções", "regiao": "brasil", "popularidade": "alta",
        "descricao": "A 10ª Copa do Mundo Feminina e a primeira na América do Sul: 32 seleções e 64 jogos em oito sedes brasileiras. O Brasil abre o torneio contra a Nova Zelândia no Maracanã, que também recebe a final.",
        "temporada": "24/06 a 25/07/2027", "horarios": "Datas oficiais da FIFA; horários de cada jogo entram em seguida.",
        "onde_assistir": ["TV Globo e Globoplay", "SporTV", "CazéTV"], "atualizacao": "Manual",
        "destaques": ["Abertura: Brasil x Nova Zelândia, 24/06, Maracanã", "Final: 25/07, Maracanã", "O Brasileirão para durante a Copa"],
        "equipes": [], "tabelas": [],
        "fontes": [{"nome": "Calendário da Copa Feminina – Diário do Rio", "url": "https://diariodorio.com/maracana-recebera-abertura-e-final-da-copa-do-mundo-feminina-de-2027-veja-o-calendario/index.html"},
                   {"nome": "Jogos no Rio – Revista Oeste", "url": "https://revistaoeste.com/esporte/copa-do-mundo-feminina-2027-jogos-rio-de-janeiro/"}],
    })
    (DATA / "competicoes.json").write_text(json.dumps(comps, ensure_ascii=False, indent=2), encoding="utf-8")
    evs = [
        {"competicao": "copa-feminina", "etapa": 1, "tipo": "evento", "sessao": "Copa do Mundo Feminina", "evento": "Torneio (64 jogos em 8 sedes)", "local": "Brasil",
         "inicio": "2027-06-24", "fim": "2027-07-26", "dia_inteiro": True, "horario_estimado": True},
        {"competicao": "copa-feminina", "etapa": 2, "tipo": "jogo", "sessao": "Brasil x Nova Zelândia", "evento": "Abertura · Grupo A", "local": "Maracanã, Rio de Janeiro",
         "inicio": "2027-06-24", "fim": "2027-06-25", "dia_inteiro": True, "horario_estimado": True, "times": ["BRA", "NZL"], "obs": "Horário a confirmar."},
        {"competicao": "copa-feminina", "etapa": 3, "tipo": "playoff", "sessao": "Final", "evento": "Final da Copa do Mundo Feminina", "local": "Maracanã, Rio de Janeiro",
         "inicio": "2027-07-25", "fim": "2027-07-26", "dia_inteiro": True, "horario_estimado": True, "obs": "Horário a confirmar."},
    ]
    (DATA / "eventos" / "copa-feminina.json").write_text(json.dumps(evs, ensure_ascii=False, indent=1), encoding="utf-8")

    # Finais da NBA: a NBA ainda não divulgou; o Jogo 1 costuma ser numa quinta do início de junho
    p = DATA / "eventos" / "nba.json"
    nba = [e for e in json.loads(p.read_text(encoding="utf-8")) if e["sessao"] != "NBA Finais"]
    nba.append({"competicao": "nba", "etapa": len(nba) + 1, "tipo": "playoff", "sessao": "NBA Finais", "evento": "Final da temporada 2026-27 · melhor de 7",
                "local": "A definir (EUA)", "inicio": "2027-06-04T00:30:00Z", "fim": "2027-06-04T03:00:00Z", "horario_estimado": True,
                "uid": "nba-2027-finais-jogo1", "obs": "Data estimada do Jogo 1 (a NBA ainda não divulgou). A série vai até cerca de 22/06."})
    p.write_text(json.dumps(nba, ensure_ascii=False, indent=1), encoding="utf-8")
    print("grandes eventos: Copa Feminina e Finais da NBA")


if __name__ == "__main__":
    main()
