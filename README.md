# Calendário Esportivo 2027

Site estático com o calendário esportivo de 2027 em horário de Brasília, com filtros por tipo de esporte, região, popularidade e competição. Cada categoria tem sua página, com calendário, estatísticas, equipes e onde assistir. A assinatura no Google Agenda, Outlook ou iPhone é feita em 1 clique e se atualiza sozinha.

Fase 1: automobilismo — F1, F2, F1 Academy, IndyCar, F4 Brasil, MotoGP, Isle of Man TT, Stock Car, NASCAR Brasil, NASCAR Cup, DTM, WEC, IMSA, GT World Challenge Europe, 24h Nürburgring, Porsche Supercup, Porsche Cup Brasil, WRC, Dakar, Sertões, Copa Truck e AIR RACE X.

Scripts de dados: `gerar_dados_iniciais.py` (F1, Stock Car, NASCAR Brasil) e `gerar_motor_extra.py` (demais categorias). Eventos sem horário divulgado entram como dia inteiro (`dia_inteiro: true`).

## Como publicar (GitHub Pages)

1. Crie um repositório público no GitHub, por exemplo `calendario-esportivo`, e envie todos estes arquivos.
2. Em **Settings › Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)`.
3. Edite `config.json` e coloque o endereço do site:
   ```json
   {"base_url": "https://SEU-USUARIO.github.io/calendario-esportivo/"}
   ```
4. Ao enviar o `config.json`, o GitHub Actions gera o site de novo com os links de assinatura ativos.
5. Em **Settings › Actions › General**, permita *Read and write permissions* para o workflow conseguir salvar as atualizações.

## Atualização automática

- `.github/workflows/atualizar.yml` roda todo dia às 06:17 (Brasília).
- **F1:** calendário e classificação vêm da API aberta Jolpica (sucessora do Ergast).
- **Stock Car e NASCAR Brasil:** não têm API pública. Os dados ficam em `data/eventos/*.json` e são editados à mão. Os horários estimados ficam com `"horario_estimado": true` até sair a programação oficial de cada etapa.

## Estrutura

```
data/competicoes.json      metadados, destaques, equipes, tabelas, fontes
data/eventos/<id>.json     sessões (horário em UTC)
scripts/build.py           gera index.html e ics/*.ics
scripts/atualizar_f1.py    atualiza a F1 pela API Jolpica
src/index.template.html    modelo do site
ics/                       feeds para assinatura: <id>.ics (tudo), <id>-sem-treinos.ics,
                           <id>-corridas.ics (corridas + sprints), <id>-principal.ics
```

Para gerar localmente: `python scripts/build.py`

## Esportes com bola (fase 2)

- **NBA**: jogos de 2027 da temporada 2026-27 (tabela oficial), All-Star, play-in e início dos playoffs.
- **NFL**: semanas 17 e 18 da temporada 2026, playoffs e Super Bowl LXI. A temporada 2027 entra quando a NFL divulgar a tabela (maio).
- Cada time tem um feed próprio (`ics/nba-lal.ics`, `ics/nfl-kc.ics`...) com os jogos dele e as datas dos playoffs.
- `scripts/gerar_nba_nfl.py` gera os dados iniciais; `scripts/atualizar_bola.py` (no GitHub Actions) troca pela tabela oficial da NBA, pela API da ESPN para a NFL e preenche as classificações. Esse script não pôde ser testado aqui (sem acesso a esses sites); confira o log da primeira execução.

## Acompanhar times e detalhes

- Toque em qualquer evento para ver data, horário, local, observações e links de onde assistir.
- "Acompanhar" um time (na página da liga ou nos detalhes do jogo) o coloca em "Meus times" na página inicial, com assinatura de 1 clique e o filtro "Mostrar só meus times". Fica salvo no navegador.
- Os dados começam em 21/12/2026: entram os jogos restantes de dezembro da NBA e da NFL.

## Esportes, categorias e subcategorias

- `data/esportes.json`: categoria (a motor, com bola...) > esporte (automobilismo, motociclismo, basquete...) > subcategorias. Cada competição em `competicoes.json` aponta para o seu esporte (`esporte`) e subcategoria (`subtipo`).
- Cada esporte tem uma página (`#automobilismo`, `#basquete`...) com próximos eventos, assinatura de tudo daquele esporte (`ics/esporte-<id>.ics`), classificação e notícias.
- `scripts/atualizar_noticias.py` atualiza as notícias pelo Google Notícias no GitHub Actions (não testado aqui).

## Demais esportes (fase 3)
`scripts/gerar_outros.py` cria futebol (Brasileirão, Copa do Brasil, Libertadores, Sul-Americana, Seleção, Champions), tênis (Grand Slams), ciclismo (Giro, Tour, Vuelta), golfe (majors), radicais (X Games, paraquedismo, wingsuit), eSports (F1 Sim, Le Mans Virtual/iRacing, GT World Series, drone racing) e multiesportivos (Pan Lima 2027, Mundiais Militares, contagem para LA 2028). Usa as datas oficiais divulgadas; jogos e horários entram quando as entidades publicarem. Rode-o de novo e depois `build.py`.

## Ligas europeias e placar ao vivo
- `scripts/gerar_ligas.py` baixa a tabela 2026-27 da Premier League, La Liga, Serie A, Bundesliga e Ligue 1 do openfootball/football.json (domínio público). Jogos sem horário entram como dia inteiro. A classificação é a da ESPN de 20/12/2026.
- Placar ao vivo: o navegador consulta o placar público da ESPN (`site.api.espn.com`) a cada minuto enquanto houver jogo em andamento. Funciona no GitHub Pages; dentro do Claude a página não pode acessar outros sites, então mostra só o selo "Ao vivo" pelo horário e o link para acompanhar o placar.
