# Revisão da preparação para clustering — Grupo 21

*2 de dezembro de 2026; atualizada a 3 de dezembro de 2026, depois de duas rondas de revisão independente feitas com o Codex, a última das quais deu luz verde à Parte B, e de novo no mesmo dia com os sinais de negócio da §5 (fim da secção 2). A Parte A foi revista e reescrita com o Claude (Anthropic) a partir da primeira versão preparada com o Codex. Ao fim do dia foi acrescentada a Parte B (secção 10), implementada com o Claude a partir do plano acordado com o Codex. A 4 de dezembro, o Codex reviu os resultados da Parte B; as correções estão na secção 11.*

Este documento explica o que mudou na Parte A (preparação) do notebook [Group21_Clustering_Code.ipynb](../notebooks/Group21_Clustering_Code.ipynb), porquê, e o que a Parte B (clustering) encontrou (secção 10). Todos os números vêm dos outputs do notebook executado; a secção indicada entre parênteses (§) é a do notebook. As versões anteriores estão guardadas em `.local/`:

- a primeira versão (Codex), em `precluster-backup-2026-12-02/`;
- a versão que o Codex reviu, em `precluster-backup-2026-12-03/`.

## 1. Em resumo

- **A base tem 15.000 membros, não 15.450.** Além das 15 linhas repetidas, 450 IDs (CW015001–CW015450) são cópias de outros registos de membro, com no máximo dois campos alterados. Não afirmamos nada sobre a identidade civil das pessoas.
- **O significado dos campos foi verificado nos próprios registos.**
  - **Data de referência:** é 2024-01-01. É uma inferência operacional, porque o dicionário não a indica.
  - **Fim em 1970:** `membership_end = 1970-01-01` quer dizer que não há fim registado. O contrato estava aparentemente aberto: 3.837 dos 14.854 membros com estado interpretável (26%).
  - **Fim registado:** é o *primeiro* fim e não prova uma saída, porque 54 membros vieram depois dele.
  - **Valor 999:** em `days_since_last_visit` é um placeholder e recalcula-se a partir das datas.
- **Receita zero em revisão.** Em cinco pares, a cópia contém um valor positivo plausível. Guardámos o ID de origem e excluímos esses valores da referência económica. Receita zero, negativa ou em falta (18% dos membros) passa a desconhecida e é imputada por KNN. O erro mediano é de cerca de 1% em valores conhecidos escondidos. A imputação só serve para **colocar** estes membros: os segmentos de valor são ajustados nos 12.227 membros com receita registada.
- **Erros de unidade corrigidos:**
  - 83 receitas em cêntimos (até €3,37 milhões num só membro), mais um caso pendente com plano desconhecido;
  - 19 valores de horas de reunião em minutos;
  - 50 médias semanais de visitas multiplicadas por 10, e mais 4 apenas assinaladas para revisão.
- **Três perspetivas, com inputs principais e alternativos:**
  - valor: receita mensal e antiguidade; a alternativa junta as renovações;
  - comportamento: utilização e três intensidades; a alternativa junta a inatividade;
  - serviços de apoio: cinco flags 0/1.

  Todos os 15.000 membros têm um vetor completo em cada matriz. Na primeira versão, só 11.634 tinham ao mesmo tempo a perspetiva económica e a comportamental.
- **Primeiros sinais de negócio (§5).** Antes de qualquer clustering, os dados preparados mostram:
  - 1.453 contratos adormecidos, a quem o export atribui receita até à data de referência (um terço da soma das receitas mensais dos contratos aparentemente abertos); só a faturação da ACDC diz se pagam;
  - 29,8% de fins precoces entre os membros com pelo menos 90 dias de seguimento;
  - uma onda de 1.731 entradas no fim de 2023;
  - uma antiguidade que é só um limite inferior para os 575 membros que começam no primeiro dia dos dados.

  Ver o fim da secção 2.
- **Parte B (secção 10).** Seis segmentos finais, que resultam da fusão de quatro segmentos de valor com seis de comportamento: Core desk users (5.344), Short-stay light users (4.838), Established high spenders (1.596), Dormant long-standing (1.415), Guest hosts (1.043) e Event organisers (764). Os perfis de serviços personalizam as ofertas dentro de cada segmento. O Codex reviu estes resultados a 4 de dezembro (secção 11).

## 2. Revisões do Codex e acrescentos (3 de dezembro)

### Segunda revisão: o que mudou

O Codex reexecutou o notebook num processo novo, e as sete tabelas exportadas coincidiram byte a byte. Fez também verificações independentes a partir do CSV e confirmou:

- os duplicados: numa pesquisa exaustiva de 114.799.128 pares, 146 diferem num campo, 11 em dois e 0 em três;
- a data de referência;
- a regra dos cêntimos;
- o erro da imputação;
- as matrizes.

Levantou três objeções que mudavam decisões e várias observações menores. **Todas foram aplicadas:**

| Ponto do Codex | O que foi feito | Resultado (§) |
|---|---|---|
| **Antiguidade impossível.** O KNN imputava a antiguidade de 2 membros com fim anterior ao início e sem total de visitas. CW014633 ficava com 28,75 meses, embora tenha entrado a 26/11/2023 | A duração passa a ser receita lifetime / preço do plano, dentro dos limites das datas (início, último swipe, 2024-01-01). A receita registada mantém-se. Os dois ficam fora do conjunto de referência | CW014633: 1,15 meses. CW011779: 34,6 meses (antes 13,9, embora tenha vindo ao fim de 30,2). Asserts: antiguidade dentro das datas e receita mensal × antiguidade = receita lifetime para todos (§4, §6) |
| **O modelo de valor aprenderia o modelo de imputação**, porque a receita imputada vem do plano e dos serviços | Conjunto de referência para o valor: 12.144 receitas observadas + 83 corrigidas de cêntimos = 12.227. Os limites de winsorização da receita, a escala e (na Parte B) os clusters são aprendidos só nesses membros. Os outros 2.773 são colocados depois | `quality["value_reference"]` e `quality["revenue_source"]`, com 9 categorias de proveniência (§4, §6, §10) |
| **CW010830**: plano desconhecido, €44.596/mês, escapava à regra dos 35× | Com plano desconhecido, o rácio é calculado contra todos os planos compatíveis com os dias semanais (5 dias: full time ou dedicated desk). Ambos dão 109–143×, e ÷ 100 dá €445,96/mês. O caso fica **pendente**: não é dador, nem referência de preço, nem entra no conjunto de referência. O plano não é inferido a partir da receita | §4 |
| A inatividade mistura duas situações | Passa a input **alternativo** do comportamento, a testar à parte nos 3.837 aparentemente abertos. Das 29 inatividades maiores do que a duração, 27 passam a desconhecidas (último swipe antes do início) e 2 são limitadas à duração. Os 56 negativos convertidos em 0 ficam assinalados | §4, §7 |
| Renovações e antiguidade dariam dois votos à história contratual (ρ = 0,59) | As renovações passam a input **alternativo** do valor. Evidência nova: os membros de dedicated desk e private office com ≤ 3 meses já têm, em média, 2,6 e 2,3 renovações, contra 0,1–0,3 nos outros planos | §7 |
| Fator 10 nas visitas semanais | 4 casos com rácio entre 9 e 11 e pelo menos 10 visitas ficam assinalados para revisão, sem correção | §4 |
| Último período acima do total | 159 membros com excesso de mais de 2 visitas (157 antes da reparação dos totais) ficam assinalados, para repetir o comportamento sem eles | §3, §4 |
| Registo por membro | `repair_log_by_member` guarda o campo, a regra, o valor original, o campo e o valor preparados e a origem: 7.594 entradas para 5.088 membros, ou 11.075 com as imputações | §4, §6 |
| Validação da imputação | Parâmetros aprendidos só no treino; erro na cauda e por plano; segunda máscara com a mistura plano × antiguidade dos desconhecidos | §6 (tabela na secção 3) |
| A receita estimada é um cenário | Totais separados: €50,55 milhões registados e €13,65 milhões estimados, dos quais €2,71 milhões nos 434 zeros "em disputa" | §6 |
| Linguagem | "Cópias do mesmo registo de membro", "aparentemente aberto", "primeiro fim", MAR como hipótese de trabalho, pesquisa de duplicados completa só até 3 diferenças | §2, §3, §6 |
| README | Diz explicitamente que só as matrizes de valor e de comportamento usam StandardScaler | README |
| Comparação com a Entrega 1 | Reformulada | Secção 5 abaixo |

Nesta ronda verificámos ainda:

- **Famílias de cópias:** dois registos quaisquer da mesma família diferem, no máximo, em dois campos, por isso a transitividade não cria cadeias longas (§2).
- **Zeros "em disputa" (434):** 431 destes membros têm visitas. As contas de equipa não estão sobrerrepresentadas entre eles (27%, contra 28% no total), mas o ficheiro não diz quem pagou cada fatura. Também não se pode excluir uma isenção ou uma cobrança registada fora do ficheiro. Por isso a receita estimada para eles é tratada como cenário (§4).
- **Receitas mensais muito acima do preço do plano:** formam uma cauda contínua, sem nenhum grupo perto de 10× que indicasse outro erro de unidade. Concentram-se em utilizadores intensivos de salas de reunião e de eventos (mediana de 11,5 e 7,7 h/mês, contra 0 nos restantes), o que as torna plausíveis. Mesmo assim, não há linhas de faturação para atribuir o excesso a serviços concretos. Estes membros ficam, a winsorização limita o seu peso e a Parte B testa a sensibilidade (§9).
- **Vetores repetidos na matriz de valor:** 330 membros do conjunto de referência já partilham receita mensal e antiguidade com outro membro. Com a imputação passam a 1.008 e com a winsorização a 1.136. Não são duplicados e não se retiram (§10).

### Terceira ronda: luz verde para a Parte B

O Codex voltou a correr o notebook, a partir da raiz e de `notebooks/`: os 10 CSVs coincidiram byte a byte com o ZIP. Reconstruiu também as cinco matrizes e confirmou:

- o conjunto de referência (12.227);
- o tratamento do grupo 0 € / 999;
- as antiguidades de CW014633 e CW011779;
- o caso pendente CW010830;
- a escolha das variáveis.

Deu luz verde à Parte B e pediu duas correções pequenas, ambas aplicadas:

1. **A validação e a imputação final tratavam o plano `unknown` de forma diferente.** Na validação, esse plano tinha um preço calculado com a receita dos seus membros; na imputação final ficava sem preço. O Codex alinhou a validação com a imputação final (sem preço) e obteve 1,00% / 16,89% e 1,08% / 19,14%. Reproduzimos esses números, mas alinhámos no sentido inverso. Os membros de plano desconhecido, todos com 5 dias, recebem o preço médio dos dois planos compatíveis (full time e dedicated desk), na validação e na imputação final. É a mesma regra da verificação dos cêntimos, e nunca usa a receita do próprio membro. Razões:
   - Sem preço, a distância do KNN ignora essa coordenada. Os 32 membros de plano desconhecido com receita registada (sem contar o caso pendente) tornavam-se vizinhos "curinga" de membros de qualquer plano: com a nova regra mudam 279 das 2.765 receitas imputadas (60 em mais de 5%), em todos os planos.
   - Os 16 membros de plano desconhecido a imputar recebiam até €612/mês, acima dos dois planos compatíveis; agora ficam entre €331 e €493.
   - A validação fica em 0,95% / 16,5% (máscara aleatória) e 0,97% / 18,0% (máscara que imita os desconhecidos), melhor do que sem preço.

   A tabela por plano inclui agora a linha `unknown`, com o número de valores escondidos: 2 e 9, poucos para a avaliar sozinha (erro mediano de 11–15%).
2. **Origem das cinco receitas recuperadas.** O campo `source` destas cinco entradas do registo estava vazio, por um erro na construção da série: o índice era reindexado em vez de substituído. Agora indica a cópia, por exemplo `copy CW015431` para os €664,23 de CW001669. Um assert garante que nenhuma entrada fica sem origem.

As frases sobre os zeros "em disputa" e sobre as receitas acima do preço do plano foram ajustadas como o Codex sugeriu (ver acima).

A nova regra mudou alguns outputs. O conjunto de referência (12.227), as suas escalas e os limites de winsorização da receita ficam iguais.

| Output | Antes | Agora |
|---|---|---|
| Receita estimada | €13.647.436 | €13.647.332 |
| Membros limitados pela winsorização da receita | 260 | 265 |
| Vetores de valor partilhados (após imputação / após winsorização) | 982 / 1.107 | 1.008 / 1.136 |

Acrescentámos ainda uma medida à §10: a parte da variância de cada input explicada pelo plano (η²). O plano explica 67% da variância do log da receita mensal e 36% da da antiguidade, mas quase nada dos inputs de comportamento (η² ≤ 0,04). Os segmentos de valor vão, portanto, seguir em parte os planos; a Parte B tem de mostrar o que acrescentam (antiguidade e gasto em serviços).

### Depois da luz verde: sinais de negócio antes do clustering

Depois da terceira ronda, comparámos a Parte A com o notebook de EDA de outro grupo que teve nota máxima na Entrega 1, com o mesmo dataset. Serviu só de referência de forma e de leitura de negócio: não copiámos texto nem código, e cada número novo vem do nosso código, sobre os dados já preparados. Esse notebook tira mais conclusões para a ACDC e explica melhor cada decisão; a nossa preparação é mais sólida nos dados (as 450 cópias, a imputação validada, os segmentos de valor ajustados só na receita registada). Juntámos as duas coisas sem mexer no pipeline:

- **Topo do notebook:** um índice das 12 secções e, na tabela "Entrega 1 → agora", uma coluna com o risco que cada decisão antiga trazia para o clustering (por exemplo, um falso segmento de "valor baixo" com cerca de 1.700 membros de receita zero).
- **§5:** a tabela de variáveis ganhou uma coluna com o papel de cada uma na Parte B, e há uma subsecção nova, *Business signals before clustering*, com quatro blocos de código, um gráfico mensal de entradas e fins, e três leituras. Usa só valores registados: a receita dos 12.227 membros de referência, sem os 42 membros de inatividade desconhecida.
- **§12:** um bloco com o que os dados já dizem à ACDC e três acrescentos ao plano da Parte B (secção 7 abaixo).

Duas definições: um membro **adormecido** tem o contrato aberto a 2024-01-01 e mais de 90 dias sem visitas; um **fim precoce** é um primeiro fim registado nos primeiros 90 dias. O que a §5 mostra:

- **Adormecidos.** São 1.453, com uma mediana de 191 dias sem visitas. A receita registada cobre 23–27 meses do preço do plano, contra 19–21 meses até à última visita: o export atribui-lhes receita até à data de referência. Juntos valem um terço da soma das receitas mensais dos contratos aparentemente abertos. *(Redação corrigida depois da ronda 2 da Parte B; ver abaixo.)*
- **O plano não é o segmento.** O dedicated desk tem um terço de adormecidos (utilização mediana de 0,02) e, entre os restantes, os utilizadores mais intensivos (0,83). O full time é mais barato do que o dedicated desk (€313 contra €407 por mês) e muito menos usado: 1,6 visitas por semana para 5 dias pagos. O private office tem a utilização mais baixa (0,15) e nenhum adormecido.
- **Fins precoces e recém-chegados.** 27,5% dos membros têm um fim precoce, e no hot desk são 45%; 87% dos contratos de hot desk ainda abertos começaram no fim de 2023. As entradas caíram de 487–646 por mês em fevereiro–dezembro de 2021 para 139–225 nos primeiros nove meses de 2023, e de outubro de 2022 a novembro de 2023 houve mais fins do que entradas em todos os meses. Em outubro–dezembro de 2023 entraram 1.731 membros (11,5%), 89% ainda abertos. Por isso a antiguidade curta tem dois significados: dos 5.911 membros com menos de 3 meses, 73% têm um fim registado e 1.536 estão abertos, todos da onda do fim de 2023.
- **Antiguidade censurada.** 575 contratos começam a 1 de janeiro de 2021, o primeiro dia dos dados; nenhum outro dia desse mês tem mais de 39. A antiguidade destes membros é um limite inferior: pelo menos 36 meses para os 92% que continuam abertos.
- **País** (onde o membro ou a sua empresa está sediado). Nos seis países estrangeiros identificados, 40–46% dos membros estão nos três planos mais caros, contra 26% em Portugal, e a receita mensal mediana é de €251–295, contra €193. O país descreve os segmentos, mas não entra na distância.

Nenhum destes sinais é um resultado de clustering: são padrões que os segmentos da Parte B têm de reproduzir ou explicar.

**Verificação.** O notebook tem agora 57 células (24 de código) e corre sem erros nem avisos em cerca de 9 segundos. Os 20 blocos de código que já existiam dão exatamente os mesmos outputs e as 10 tabelas do ZIP são idênticas byte a byte, portanto nenhuma decisão das rondas anteriores mudou. O Codex ainda não reviu estes acrescentos: seguem na próxima ronda, com a estratégia da Parte B.

### Correções de redação depois da ronda 2 da Parte B (3 de dezembro)

O Codex reviu estes sinais na estratégia da Parte B e aprovou cinco correções. Mudam só textos e bases de cálculo da §5 e da §12; os dados e as matrizes não mudam.

- **Adormecidos, sem "continuam a pagar".** Medimos a dormência só nos contratos abertos com mais de 90 dias desde o início, os únicos que a podem ter: são 2.292 (com inatividade conhecida) e 1.453 estão adormecidos (63%). Por plano: 82% em full time, 75% em flex, 67% em dedicated desk e nenhum dos 90 hot desk nem dos 252 private office. Os 38% sobre todos os abertos ficam diluídos por quem entrou há menos de 90 dias. O export atribui-lhes receita até à data de referência, mas só a faturação diz se pagam. Os fins registados quase nunca vêm depois de uma ausência longa (47 de 10.988, mediana de 10 dias entre a última visita e o fim). Há duas leituras: quem deixa de vir raramente cancela, ou parte destes contratos acabou sem fim registado. A assimetria justifica cruzar os 1.453 com contratos, faturas e recebimentos, mas não permite estimar quantos fins se perderam.
- **Fins precoces com seguimento de pelo menos 90 dias:** 3.963 de 13.292 (29,8%); hot desk 49,7%, flex 29,9%, full time 18,1%. Os 27,5% sobre toda a base incluem quem ainda não teve tempo para um fim precoce.
- **País: planos, não preços.** Nos cinco planos conhecidos e com receita registada, a mediana é €192 em Portugal (8.362 membros) e €280 nos seis países nomeados (3.167). Com a mistura de planos de Portugal, a destes passa a €210, e dentro de cada plano pagam entre 1% menos e 8% mais.
- **Os 575 inícios a 1/1/2021:** truncamento no início dos dados ou registo em lote; a ordem real entre eles é desconhecida. Sai a frase "Tenure still ranks members correctly".
- **§12:** os sinais acima e o plano da Parte B acordado na ronda 2.

**Verificação.** Mudaram 4 blocos de código (§5: tabela dos planos, receita dos adormecidos, datas de início, país) e os respetivos textos. Os outros 20 blocos dão exatamente os mesmos outputs e as 10 tabelas do ZIP são idênticas byte a byte.

## 3. O que mudou face à Entrega 1 e à primeira versão

| Tema | Entrega 1 | Primeira versão (Codex) | Agora | Evidência |
|---|---|---|---|---|
| Unidade de análise | 15.450 IDs | 15.000 representantes, com uma cobertura diferente em cada perspetiva | 15.000 membros, com o mapa cópia → membro guardado | 157 pares diferem em 1–2 campos e todos envolvem um ID acima de CW015000; nenhum par difere em exatamente 3 campos (§2) |
| `membership_end = 1970-01-01` | Data desconhecida | Data desconhecida | Sem fim registado: aparentemente aberto em 2024-01-01 → `is_active`. `False` não é churn confirmado | Em 92,6% destes membros, último swipe + `days_since_last_visit` = 2024-01-01 (§3) |
| `days_since_last_visit = 999` | Mantido; recência adiada | Fora da distância | Placeholder recalculado a partir das datas (1.245 membros) | Fim (ou 2024-01-01) − último swipe reproduz o campo em 98,5% dos membros (§3–4) |
| Receita = 0 | Tratada como valor observado | Grupo zero/999 fora da perspetiva económica | Desconhecida → imputada, só para colocar membros | Nos 5 pares em que só a receita e a recência diferem, a cópia tem 0,90–1,15 × a receita esperada (§2, §4) |
| Receitas extremas | Mantidas | Mantidas (P99 e ÷ 100 só como cenários) | 83 valores em cêntimos ÷ 100, mais 1 pendente com plano desconhecido | Rácio ≈ 100 × o preço do plano; nenhum membro entre 20× e 50× (§4) |
| Horas de reunião > 1.000 | Mantidas | Assinaladas como suspeitas, sem correção | 19 valores em minutos ÷ 60 | Todos inteiros, ao passo que 91% dos outros valores positivos têm decimais; corrigidos, ficam entre 0,7 e 31 h/mês (§4) |
| Regra de utilização | — | Exclusão estrita: 1.263 membros sem perspetiva comportamental | Todos mantidos; 159 com excesso de mais de 2 visitas ficam assinalados | 7% têm mais visitas no último período do que no total, mas o excesso é de 1–2 visitas em 85% dos casos e 78% têm contratos ≤ 61 dias (§3) |
| Receita desconhecida | Excluída em cada análise | Excluída da perspetiva económica (12.616 membros com essa perspetiva) | KNN para colocar membros; segmentos de valor ajustados nos 12.227 com receita registada | Mais frequente em private office (25% vs 15% em hot desk; V de Cramér 0,07) e em membros mais antigos (12,5 vs 8,6 meses); MAR como hipótese de trabalho (§6) |
| `Tech` | Categoria própria | Categoria própria | = Information Technology | A cópia de um membro de Information Technology aparece com `Tech` (§2) |
| Idade inválida | Imputada pela mediana | Desconhecida, usada só no perfil | Igual à primeira versão | A idade não entra nas distâncias |
| Perspetivas | — | Económica (receita e renovações) e comportamental (utilização e n.º de serviços) | Valor, comportamento e serviços de apoio, com inputs principais e alternativos | Spearman máximo entre inputs principais: 0,54 / 0,34 / 0,24 (§7–10) |
| Alternativas | — | 14 preparações | Uma preparação, com duas matrizes alternativas e flags por membro | A robustez testa-se na Parte B |

**Receita imputada: como foi validada (§6).** Escondemos 1.785 receitas mensais conhecidas (15%). Imputámo-las com parâmetros aprendidos só nos restantes membros e medimos o erro:

| Método | Erro mediano | Percentil 90 do erro | Erro > 25% | Spearman com o valor real |
|---|---|---|---|---|
| Mediana do plano | 9,38% | 24,5% | 9,6% | 0,834 |
| KNN com todas as variáveis (k = 5) | 3,24% | 22,4% | 7,2% | 0,957 |
| **KNN com os fatores da receita (k = 5)** | **0,95%** | **16,5%** | **5,4%** | **0,975** |
| KNN com os fatores da receita (k = 10) | 1,12% | 17,8% | 5,3% | 0,972 |
| Igual (k = 5), com uma máscara que imita os desconhecidos | 0,97% | 18,0% | 5,8% | 0,977 |

Os fatores da receita (§3) são:

- o preço do plano;
- as nove flags de serviços;
- a intensidade de uso de salas de reunião, espaço de eventos e guest passes;
- a antiguidade.

A utilização, a inatividade e as renovações pioram a imputação, porque trazem vizinhos que usam o espaço da mesma forma mas não pagam o mesmo.

Por plano, o percentil 90 chega a 21–24% em full time e, na segunda máscara, em private office. Dentro de cada um dos cinco planos a ordenação é mais fraca: Spearman de 0,29 a 0,95, mais baixo em private office, onde os preços variam menos. A imputação põe o membro no nível de preço certo, mas não numa posição precisa dentro do plano. O plano `unknown` tem só 2 e 9 valores escondidos (erro mediano de 11–15%), poucos para o avaliar sozinho. Os membros deste plano recebem, na validação e na imputação final, o preço médio dos planos compatíveis com 5 dias (secção 2).

**Perspetivas (§8–10).**

| Perspetiva | Pergunta de negócio | Inputs principais | Alternativa (Parte B) | Preparação |
|---|---|---|---|---|
| Valor | Quanto traz o membro, e durante quanto tempo? | log da receita mensal, antiguidade (meses) | + renovações | Winsorização P1/P99 da receita e StandardScaler, aprendidos nos 12.227 membros de referência |
| Comportamento | Como usa o espaço? | utilização, log(1 + horas de reunião, horas de eventos e guest passes por mês) | + log(1 + dias sem visita) | log(1 + x), winsorização P99, StandardScaler |
| Serviços de apoio | De que serviços depende? | print, mail handling, phone booths, day passes, storage | — | Binárias 0/1, sem padronização |

Ficam **fora das distâncias**, e servem para descrever e avaliar os segmentos:

- plano e tipo de conta;
- demografia;
- `is_active`;
- receita lifetime;
- flags de qualidade.

## 4. O que se manteve da primeira versão

- A procura de quase-duplicados com quatro blocos disjuntos de campos (princípio do pombal) e o exemplo CW001669 / CW015431. Os pares encontrados são os mesmos 157. Um passa de 2 para 1 diferença, porque agora `Tech` = Information Technology.
- Zeros estruturais apenas quando a quantidade falta e a flag indica que o serviço nunca foi usado. Quantidades negativas passam a desconhecidas. As 55 horas de reunião positivas com flag falsa corrigem a flag.
- Idade fora de 10–120 passa a desconhecida e não é imputada.
- Spearman para decidir redundância, com Pearson ao lado, e V de Cramér para plano × serviços.
- Plano, demografia e datas fora das distâncias; padronização separada por perspetiva.
- Um arquivo com as matrizes e o mapa de IDs, agora em `data/processed/preclustering/`.

## 5. O que corrigir no relatório final face à Entrega 1

O professor apontou seis aspetos:

- duplicados;
- mecanismo dos valores em falta;
- escolha da correlação;
- tipos de dados aceites pelos algoritmos;
- interpretação de negócio;
- consistência gráfica.

A Parte A responde a cada um (§2, §6, §7, §8; os gráficos mantêm o estilo da Entrega 1). Em concreto:

1. **As contagens da Entrega 1 usavam 15.450 IDs**, dos quais 450 são cópias (3% do ficheiro). Os números citados no relatório final devem vir do notebook novo.
2. **As medianas de receita mudam por várias razões ao mesmo tempo, não por uma só regra:**
   - saem as 450 cópias;
   - zeros e negativos deixam de contar como receita;
   - 83 valores em cêntimos são divididos por 100;
   - a mediana passa a ser calculada sobre a receita registada depois destas regras.

   A mediana da receita lifetime registada é de €21.444 em private office (EDA ≈ €20.000) e de €11.046 em dedicated desk (EDA €10.379). As conclusões qualitativas mantêm-se. Ao comparar, dizer que alterações de população e de tratamento explicam a diferença, sem atribuir a subida a uma só regra.
3. **A medida de receita desconhecida também mudou.** Na Entrega 1 só contavam os campos vazios; hoje esses campos são 11,9% em private office e 4,6% em hot desk. A nova medida inclui também zeros e negativos: 25,1% e 15,4%. As duas percentagens não medem o mesmo e não se devem comparar diretamente.
4. **O resultado da utilização mantém-se:** as medianas são as mesmas da Entrega 1, 14,79% em private office e 73,60% em dedicated desk.
5. **Havia informação recuperável:**
   - A data de 1970 indica contratos aparentemente abertos: 13% dos membros hot desk, contra 57% dos dedicated desk.
   - A recência de 1.245 dos 1.258 membros com 999 recalcula-se a partir das datas.
6. **A imputação da idade pela mediana deixa de ser necessária:** a idade só descreve segmentos, por isso fica desconhecida quando é inválida.

## 6. Hipóteses que o grupo tem de saber defender

- **As 450 cópias são cópias do mesmo registo de membro.**
  - As diferenças são pequenas: idade ±1–3 anos, último swipe ±1–7 dias, recência ±1–5 dias, ou o fim substituído pelo placeholder de 1970.
  - Todas as cópias têm ID acima de CW015000, apesar de o ID nunca ter sido usado na comparação.
  - A pesquisa por blocos é completa até 3 diferenças. Os pares com 4 ou mais diferenças que aparecem entre os candidatos são membros distintos com perfis simples parecidos.
  - No universo completo há 158 pares com 4–6 diferenças (contagem exaustiva do Codex), todos acima do limiar.
- **A data de referência 2024-01-01 é uma inferência operacional.** `is_active = False` quer dizer "tem um primeiro fim registado", não churn confirmado.
- **O padrão zero/999 sugere problemas de registo. A imputação adota MAR condicionado ao plano e à antiguidade como hipótese de trabalho.**
  - É uma hipótese de trabalho: não é possível testar se a falta depende da própria receita (MNAR).
  - Para análises só com receita registada, usar `quality["value_reference"]`, e não `revenue_unknown`.
- **Os 434 zeros "em disputa"** podem ser isenções ou cobranças registadas fora do ficheiro; o ficheiro não diz quem pagou cada fatura. A receita estimada para eles (€2,71 milhões) é um cenário, não receita faturada.
- **Receitas acima de 4× o preço do plano** são plausíveis, porque se concentram em quem usa muito salas e eventos. Mas não há linhas de faturação que atribuam esse excesso a serviços concretos. Ficam na análise e a Parte B testa a sensibilidade dos segmentos de valor a estes membros.
- **Erros de unidade.** A origem não é confirmável e deve ser confirmada com a ACDC. Todos estão assinalados em `quality`. A Parte B repete as análises sem as 83 correções de cêntimos e com as horas de reunião sem conversão.
- **Plano inferido.** Nos 52 planos em falta com 7 dias, assume-se private office, o único plano com 7 dias; é uma hipótese explícita e assinalada. Os 49 com 5 dias ficam `unknown`.
- **`inactivity_days`** mede coisas diferentes:
  - nos contratos aparentemente abertos, dias desde a última visita;
  - nos contratos com fim registado, dias sem vir antes desse fim.

  Por isso é input alternativo. Na Parte B, verificar se os clusters de comportamento se limitam a separar abertos de fechados.
- **Renovações.** Dependem do plano mais do que da antiguidade, por isso entram só na alternativa. Verificar que os segmentos de valor não são apenas escalões de antiguidade ou de plano.

## 7. O que falta: Parte B (clustering)

*Atualização de 3 de dezembro: a Parte B está feita (secção 10). Este era o plano inicial. O plano seguido é o que foi acordado com o Codex na ronda 2, no fim da §12 do notebook.*

O enunciado pede pelo menos dois algoritmos por perspetiva e uma solução final integrada. A entrega é a 3 de janeiro de 2027: 55 pontos para o relatório e 5 para o notebook.

| Perspetiva | Matrizes | Algoritmos | Notas |
|---|---|---|---|
| Valor | `X_value` (2 inputs); `X_value_alt` (+ renovações) | K-means (Lab 09) e hierárquico Ward (Lab 08); GMM opcional (Lab 12) | Ajustar nos 12.227 de referência e colocar os 2.773 depois |
| Comportamento | `X_behavior` (4 inputs); `X_behavior_alt` (+ inatividade) | K-means e DBSCAN/HDBSCAN ou mean shift (Labs 11–12) | As três intensidades têm 66–88% de zeros, o que justifica comparar com um método de densidade |
| Serviços de apoio | `X_services` (5 binárias) | K-means em 0/1 ponderado pela frequência dos padrões; hierárquico com Jaccard e average linkage | Só 32 padrões possíveis; Ward e GMM pressupõem variáveis contínuas |

Passos:

1. **Valor:**
   - K-means e Ward no conjunto de referência, com os próprios escaladores; comparar 2 e 3 inputs.
   - Colocar os 2.773 restantes com uma regra própria de cada método e assinalar as colocações instáveis.
   - Reportar a cobertura e a parte de receita imputada em cada segmento.
   - Comparar com um ajuste nos 15.000 (ARI e tabelas de transição nos mesmos IDs).
   - Repetir sem as 83 correções de cêntimos e sem os membros que pagam mais de 4× o preço do plano.
   - Ler a antiguidade dos 3.837 contratos aparentemente abertos como antiguidade até à data, porque o contrato ainda não acabou, e a dos 575 que começam no primeiro dia dos dados como um limite inferior.
   - Perfilar os membros com antiguidade curta por estado: os fins precoces e os recém-chegados do fim de 2023 pedem ações diferentes.
   - Nos perfis, mostrar a receita registada e a estimada em separado, e manter "valor indeterminado" quando os cenários discordam.
2. **Comportamento:**
   - K-means e um método de densidade respondem a perguntas complementares.
   - Reportar a fração de ruído do DBSCAN e a sua composição por plano e tipo de conta. Os outliers não se retiram automaticamente, e o DBSCAN não serve de filtro universal antes de comparar os métodos.
   - Testar a inatividade à parte, em particular nos 3.837 aparentemente abertos, onde identifica os 1.453 adormecidos da §5, e mostrar a percentagem de adormecidos em cada perfil.
   - Repetir sem os 159 membros com `last_period_above_total_by_3plus` e com as horas de reunião sem conversão.
3. **Serviços:**
   - Usar a distância de Jaccard definida para perfis vazios: 0 entre dois vazios e 1 entre um vazio e um não vazio.
   - Distinguir a análise dos 32 perfis com o mesmo peso da análise ponderada pelo número de membros.
   - Reportar os tamanhos em membros (4.487 no perfil vazio) e ver se esse grupo leva a uma ação útil.
4. **Escolha e fusão (Lab 10):**
   - Comparar pelo menos dois métodos por perspetiva: silhouette na distância correspondente, dimensão dos grupos, estabilidade em reamostragens e utilidade para a ACDC. O R² cresce sempre com k.
   - Na fusão, dizer o peso de cada perspetiva e quantos membros há em cada combinação de labels.
   - Uma árvore de decisão que explica os segmentos avalia-se pela fidelidade num conjunto separado; não valida, por si, a existência dos segmentos.
5. **Integração:**
   - O plano explica 67% da variância do log da receita mensal (§10), por isso dizer o que os segmentos de valor acrescentam ao plano: antiguidade e gasto em serviços.
   - Verificar se a perspetiva de serviços acrescenta uma ação para além do plano.
   - Verificar se a receita imputada (construída com os serviços) duplica a influência dos serviços.
6. **Perfis e ações:**
   - Descrever os segmentos com os descritores que ficaram fora da distância: plano, `is_active`, receita lifetime registada e estimada, idade, indústria e país.
   - Traduzir cada segmento em ações para a ACDC: venda de serviços adicionais, retenção e desenho dos planos.

## 8. Relatório e uso de IA

- O enunciado (§6.3) permite ferramentas de IA, mas exige um anexo *AI Usage Statement* com as ferramentas usadas e a forma como foram usadas. Neste trabalho foram usados:
  - o OpenAI Codex, para a primeira versão da preparação, para duas rondas de revisão independente, a 3 de dezembro, e para a revisão dos resultados da Parte B, a 4 de dezembro;
  - o Claude, para a auditoria dos dados, a reescrita da Parte A, a aplicação das revisões e a implementação e escrita da Parte B.

  O fim da §12 e o fim da §18 do notebook têm notas sobre isto.
- O grupo é responsável pelas decisões. Antes da Parte B, convém que cada elemento leia as §2–§6 do notebook e consiga explicar as hipóteses da secção 6 deste documento.

## 9. Ficheiros

- `notebooks/Group21_Clustering_Code.ipynb`: as Partes A e B, executadas (134 células, 51 de código, sem erros nem avisos). Corre a partir da raiz do repositório ou de `notebooks/` em cerca de 100 segundos (a Parte A em cerca de 10), e os ficheiros exportados são idênticos byte a byte nas duas formas.
- `data/processed/preclustering/Group21_PreClustering_Data.zip` (ignorado pelo Git), com 10 tabelas:
  - `member_table`;
  - `matrix_value` e `matrix_value_with_renewals`;
  - `matrix_behavior` e `matrix_behavior_with_inactivity`;
  - `matrix_services`;
  - `scaling_parameters`;
  - `duplicate_copies`;
  - `repair_log` e `repair_log_by_member`.
- `data/processed/clustering/Group21_Segments.csv` (ignorado pelo Git): para cada membro, o segmento de valor, o de comportamento, o perfil de serviços e o segmento final, com 8 flags: referência de valor, colocação de valor sensível, segmento final sensível, combinação sem referência num cenário, aberto em 2024-01-01, adormecido (verificação da faturação), onboarding (primeiros 90 dias) e elegível para a ação do segmento.
- `README.md`: a secção *Deliverable 2: clustering* descreve as Partes A e B. `requirements.txt`: foram acrescentados `scipy` e, para o SOM, `minisom==2.3.6`.
- `.local/precluster-backup-2026-12-02/`: a primeira versão do notebook, do ZIP e do README.
- `.local/precluster-backup-2026-12-03/`: a versão revista pelo Codex (notebook, ZIP, README e a revisão de 2 de dezembro).
- `review/Group21_PreClustering_Prompt.md`: o pedido de revisão original, sem alterações.

## 10. Parte B: o que foi feito e o que encontrou (3 de dezembro)

A Parte B (§13–§18 do notebook) segue o plano acordado com o Codex na ronda 2 (fim da §12). O notebook tem agora 131 células (50 de código) e corre de ponta a ponta sem erros nem avisos em cerca de 100 segundos. Os blocos de código da Parte A que não mudaram dão exatamente os mesmos outputs, e as 10 tabelas do ZIP continuam idênticas byte a byte. Todos os números abaixo vêm dos outputs do notebook.

| Perspetiva | Métodos comparados | Escolha | Porquê |
|---|---|---|---|
| Valor (§13) | K-means e Ward, k de 2 a 8 | K-means, k = 4 | Tirando k = 2, a silhouette e a concordância entre métodos são máximas em k = 4 (ARI 0,778). O K-means é muito mais estável em subamostras (ARI mediano 0,992, contra 0,751 do Ward) |
| Comportamento (§14) | K-means e Ward com 4 e 5 inputs, DBSCAN, SOM | K-means, 5 inputs, k = 6 | É o menor k em que o K-means isola quem deixou de vir: um segmento de 1.669 membros, 87% adormecidos, que contém os 1.453 adormecidos. É estável (0,995). Na grelha do DBSCAN há um grupo denso dominante e nenhum segundo grupo do tamanho de um segmento; com eps = 0,5 e min_samples = 10, 98% dos Event organisers ficam como ruído |
| Serviços (§15) | Average linkage com Jaccard; K-means | Average linkage, só como descrição | Seis perfis, cada um ancorado num serviço. Dependem da ordem dos empates (ARI mediano 0,71), por isso ficam fora da fusão |
| Fusão (§16) | Ward ponderado pela dimensão; sem pesos; ajustado em todos os membros; três perspetivas | Ward ponderado, valor × comportamento | Seis segmentos com R² 0,652, iguais sem pesos e com o ajuste em todos os membros (ARI 1,000), e estáveis quando o procedimento inteiro é reajustado em subamostras de 80% (0,996). No mesmo espaço de três blocos, a fusão de três perspetivas ajusta pior (R² 0,463 contra 0,481) |

**Os seis segmentos finais (§17)**

| Segmento | Membros | Retrato | Ação proposta | Alcançáveis agora |
|---|---|---|---|---|
| Core desk users | 5.344 | Uso elevado da franquia do plano (utilização 0,81; mediana de 2,08 visitas por semana), sobretudo flex e hot desk, €190/mês | Teste de upgrade para flex nos membros hot desk que usam pelo menos 90% dos seus dois dias por semana | 136 de 955 abertos |
| Short-stay light users | 4.838 | 1,9 meses e utilização 0,31; 3.860 dos 4.099 seguidos 90 dias (94%) acabaram nesse prazo | Onboarding nos primeiros 90 dias, por regra, para os 1.528 recém-chegados de todos os segmentos | 594 de 686 abertos |
| Established high spenders | 1.596 | A maior receita acumulada (mediana de €12.801 registados): €436/mês durante 28,5 meses; sobretudo dedicated desk e private office | Prioridade na renovação e gestor de conta | 486 abertos |
| Dormant long-standing | 1.415 | 1.373 aparentemente abertos (97,8% dos 1.404 com estado conhecido), mediana de 193 dias sem visita | Verificar contratos, faturas e recebimentos dos 1.453 adormecidos; depois, perguntar aos que ainda pagam se a morada comercial lhes é útil, antes de um teste de reativação | 1.364, mais 89 adormecidos em Short-stay light users |
| Guest hosts | 1.043 | 2,8 passes de convidado e 4,2 h de salas de reunião por mês, €381/mês | Pacote de anfitrião (passes com horas de sala) | 218 abertos |
| Event organisers | 764 | O maior gasto mensal (€570), com 5,4 h de espaço de eventos por mês; o export não diz que serviço paga a receita acima do preço do plano | Pacote de eventos com reserva antecipada | 119 abertos |

Dos 3.837 membros aparentemente abertos, 2.917 cumprem a regra da ação do seu segmento. Somando a verificação da faturação e o onboarding, que se aplicam a todos os segmentos, as regras abrangem 3.659; 281 podem receber onboarding e uma oferta, e o onboarding vem primeiro. Cada ação tem uma medida de sucesso (secção 11).

**Decisões que o grupo tem de saber defender**

- **Seis segmentos e não cinco.** A árvore da fusão, sozinha, sugere cinco, porque o maior salto de custo é o de cinco para quatro. Ficámos com seis porque a passagem de seis para cinco juntaria Guest hosts e Established high spenders, que pedem ofertas diferentes. Com sete, o R² subiria de 0,652 para 0,685 e os Core desk users dividir-se-iam por antiguidade, mas a maioria dos abertos de cada lado entrou no fim de 2023 (294 de 458, 64%, e 467 de 497, 94%): a divisão separa histórias diferentes, mas ainda não justifica outra campanha.
- **Comportamento com k = 6, apesar de uma silhouette mais baixa** (0,385, contra 0,452 em k = 4): é o menor k que separa os adormecidos. Com quatro inputs, os adormecidos ficam num segmento de 6.179 membros, só 23,5% deles adormecidos.
- **É a regra, e não o segmento, que decide quem contactar.** A verificação da faturação abrange os 1.453 adormecidos, incluindo os 89 que estão em Short-stay light users. O onboarding abrange os 1.528 que entraram há menos de 90 dias, em qualquer segmento.
- **Os 94% de fins precoces dos Short-stay light users (3.860 de 4.099) são em parte construídos**, porque a antiguidade é um input. O termo de comparação é o da Parte A: 3.963 dos 13.292 membros seguidos 90 dias (29,8%), uma taxa global que inclui estes membros.
- **Os testes estatísticos usam só descritores que ficaram fora do modelo**, fixados antes de ver os segmentos e com correção de Holm. Só o grupo de país difere (V de Cramér 0,156): é uma associação descritiva, que a composição por plano, sozinha, não reproduz (permutação do país dentro do plano, exploratória: p = 0,001). Para o tipo de conta e a idade, os testes não dão evidência de diferença relevante. Testar os inputs seria circular.
- **A colocação de 512 membros com receita imputada (18,5%) é frágil:** mudariam de segmento de valor com outra estimativa plausível. Levados até ao segmento final (§16.4), 300 mantêm-no sempre, 166 mudam para outro segmento e 47 caem na única combinação sem membros de referência (um membro está nos dois casos): 212 membros, 40 deles abertos. Ficam assinalados à parte no ficheiro dos segmentos.

**O que a Parte B acrescenta aos sinais da Parte A**

- **O tratamento de correio distingue os adormecidos; a arrumação não.** 55,1% dos 1.453 adormecidos usam correio, contra 37,6% dos outros abertos com a mesma composição por plano; na arrumação, 30,3% contra 32,3%. O contraste é maior no flex (54,1% contra 13,4% no correio) e inverte-se no dedicated desk. Um contrato mantido pela morada comercial explicaria um contrato aberto sem visitas, mas as flags não têm datas: só a faturação, registos datados ou uma pergunta ao membro o confirmam. Antes de propor um plano de correio sem secretária, convém perguntar-lhes se a morada ainda lhes é útil.
- **Os Guest hosts parecem ser de dois tipos** (mapa SOM, §14.6), um contraste exploratório tirado de um só mapa cortado ao meio. Os 425 da metade esquerda do mapa vêm pouco (utilização 0,35), mas usam 7,3 h de salas e 3,5 passes por mês. Os 614 da metade direita usam a secretária (0,78) e recebem menos convidados (2,2 passes por mês).
- **Na grelha do DBSCAN, o espaço de comportamento parece um núcleo denso com uma cauda esparsa de utilizadores intensivos.** Nenhuma regulação separa os segmentos principais como grupos densos, por isso as fronteiras atravessam regiões densas. Isto ajuda a explicar as silhouettes moderadas e as diferenças entre K-means e Ward.
- **O país está associado aos segmentos.** Os membros dos seis países estrangeiros nomeados são 45,0% dos Established high spenders, contra 17,5–22,5% dos Core desk users e dos Short-stay light users. A associação pode orientar onde testar ofertas, mas não mede o retorno de uma campanha internacional.

**Correção de numeração.** Segundo os nomes dos ficheiros dos labs, o Lab 08 é o do clustering hierárquico e o Lab 09 o do K-means. A célula 0, as §13 e §15 e a tabela da secção 7 usam agora esta numeração.

**Revisto.** O Codex reviu os resultados a 4 de dezembro e deu luz verde para o relatório. A secção 11 regista as correções; esta secção já as inclui.

## 11. Revisão dos resultados da Parte B pelo Codex (4 de dezembro)

O Codex reexecutou o notebook do commit 79acb11 e deu **luz verde para escrever o relatório, mantendo os seis segmentos**. Antes de fechar os números do PDF, pediu três tipos de correção:

- levar a incerteza da receita até ao segmento final;
- separar quem as campanhas abrangem de quem só cumpre a ação do seu segmento;
- corrigir afirmações sobre uso diário, origem da receita, abandono e motivo de permanência.

Antes de mudar o notebook, recalculámos no kernel todos os números da resposta, e todos bateram certo. Os seis segmentos, os seus tamanhos e as escolhas de método não mudaram.

**O que mudou no notebook**

| Secção | Alteração |
|---|---|
| §13.3 | O gráfico de valor mostra os 12.227 de referência, e as anotações usam agora as contagens e as medianas dessa população (2.550, 1.674, 2.456 e 5.547). A tabela diz que universo usa cada coluna. |
| §14.3 | Os Event organisers lideram nas horas de eventos e de salas, mas os Guest hosts têm mais passes de convidados (2,77 contra 2,40 por mês). |
| §14.4 | A concentração dos adormecidos no Long absence mostra utilidade para este fim, não capacidade de prever saídas: a inatividade é um input. |
| §14.5 e §14.6 | O DBSCAN passa a "um grupo denso dominante na grelha", e os 98% de ruído ficam ligados a eps = 0,5 e min_samples = 10. Os dois tipos de Guest hosts são um contraste exploratório. |
| §16.1 | Os 150 membros de referência são 1,2% dos 12.227, não 1%. |
| §16.3 | Ficam visíveis o R² com sete segmentos e a parte de recém-chegados entre os abertos de cada lado (64% e 94%). A estabilidade de 0,996 fica definida com precisão. As duas fusões são comparadas no mesmo espaço. |
| §16.4 (nova) | Os quatro cenários de receita da §13.4 são seguidos até ao segmento final. |
| §17.1 | Os perfis ganham a receita acumulada e as visitas por semana, uma tabela de denominadores e uma legenda que identifica o universo de cada medida. |
| §17.2 | Cada ação tem uma medida de sucesso. O alcance das três regras juntas e as sobreposições ficam impressos. O gráfico de três painéis, com escalas diferentes, passa a um gráfico numa escala comum que mostra a regra que abrange cada membro aberto. |
| §17.3 | O correio e a arrumação dos adormecidos são comparados com os dos outros abertos, com a mesma composição por plano. |
| §17.4 | Cada teste indica quantos membros usa, e há uma permutação exploratória do país dentro do plano. |
| §17.5 | A árvore recupera 93 dos 313 Guest hosts de teste e envia 203 para Established high spenders; as ofertas seguem os segmentos, não a árvore. |
| Ficheiro dos segmentos | Três colunas novas: `final segment sensitive`, `no reference combination in a scenario` e `onboarding (first 90 days)`. `dormant membership` passa a `dormant membership (billing check)`. As 9 colunas antigas mantêm os valores. |
| §18 | As respostas incluem tudo isto. |

**Os números novos que o grupo deve conhecer**

- **A incerteza da receita até ao segmento final (§16.4).**
  - Dos 512 membros com colocação de valor sensível, 300 mantêm o segmento final nos quatro cenários e 166 mudam de segmento em pelo menos um.
  - Outros 47 caem na única combinação sem membros de referência, "Low spend, short tenure" × "Event organisers", e só no cenário do preço mediano do plano. Um membro está nos dois grupos.
  - São 212 membros distintos (1,4% de todos e 7,7% dos que têm receita imputada), 40 deles abertos. Na solução principal, os 15.000 têm segmento.
  - O efeito concentra-se nos Event organisers (127 dos 212). Destes, 81 passariam a Guest hosts através de "Moderate spend, long tenure" × "Event organisers", uma combinação com 4 membros, só 1 de referência; outros 46 ficariam sem segmento.
  - Três dos 486 Established high spenders abertos estão assinalados.
- **O alcance das ações (§17.2).** As regras abrangem 3.659 dos 3.837 abertos. Ficam de fora 178, sobretudo Core desk users que não são recém-chegados nem estão no limite do plano (166). Há 281 membros que podem receber onboarding e uma oferta: 94 de flex, 101 de anfitrião e 86 de eventos.

  | Ação | Medida de sucesso |
  |---|---|
  | Verificação da faturação | Parte confirmada como paga ou terminada; para quem ainda paga, uma visita nos 30 dias seguintes ao contacto |
  | Onboarding | Parte ainda aberta e com visitas ao dia 90, contra um grupo de controlo |
  | Upgrade para flex | Aceitação e uso do dia extra, contra um grupo de controlo |
  | Gestão de conta | Taxa de renovação e receita mantida ao fim de 12 meses |
  | Pacotes de anfitrião e de eventos | Adesão e margem incremental, contra um grupo de controlo |

- **As duas fusões no mesmo espaço (§16.3).** Os valores são calculados nos 12.227 de referência, com cada um dos três blocos a valer uma variância total de 1.

  | Fusão | R² valor | R² comportamento | R² serviços | R² dos três blocos |
  |---|---|---|---|---|
  | Valor × comportamento (os seis segmentos) | 0,642 | 0,662 | 0,138 | 0,481 |
  | Valor × comportamento × perfil de serviços | 0,596 | 0,531 | 0,261 | 0,463 |

  A terceira perspetiva melhora os serviços à custa do comportamento e do valor, e o R² dos três blocos desce. É o melhor argumento para deixar os serviços fora da fusão sem comparar R² de espaços diferentes.
- **A permutação do país dentro do plano (§17.4, exploratória).** Com o país baralhado 999 vezes dentro de cada plano, o qui-quadrado tem mediana 298,3 e máximo 398,4, contra 732,4 observado (p de Monte Carlo = 0,001). O plano explica parte da associação, mas não toda.

**Execução.** O notebook tem agora 134 células (51 de código) e corre em cerca de 100 segundos, sem erros nem avisos, a partir da raiz ou de `notebooks/`. As 40 células de código que não mudaram desde o commit 79acb11 dão outputs idênticos, imagens incluídas, e as 10 tabelas do ZIP continuam idênticas byte a byte.

**Confirmação do Codex (4 de dezembro, à tarde).** O Codex reexecutou o notebook a partir da raiz e de `notebooks/`, sem erros. O CSV dos segmentos e as 10 tabelas do ZIP saíram idênticos byte a byte, e cada membro manteve o seu segmento. Apontou dois detalhes, já corrigidos:

- os 49 membros de plano desconhecido contavam no denominador da composição por plano (§14.3 e §17.1), mas a coluna estava escondida, e nos Established high spenders as colunas visíveis somavam 98,31%; agora a coluna aparece e cada linha soma 100%;
- a §18 já não diz que os 1.731 membros da onda do fim de 2023 *vão* mudar de segmento, mas que *podem* mudar à medida que a antiguidade aumenta: uma fotografia numa data não mostra migrações.

Para o relatório, o Codex sugere três mensagens:

- **a defesa do k:** passar de cinco para seis separa Guest hosts de Established high spenders, que pedem ofertas diferentes; o sétimo segmento melhora o ajuste, mas divide os Core desk users em dois grupos cujos abertos são sobretudo recém-chegados, para quem a ação continua a ser o acolhimento;
- **a receita imputada pesa sobretudo nos Event organisers:** 127 dos 152 com receita imputada (84%) têm o segmento final sensível, e é aí que confirmar a faturação vale mais antes de personalizar uma oferta;
- **a cobertura proposta:** as regras abrangem 95,4% dos abertos (3.659 de 3.837), e a eficácia mede-se depois pelos indicadores dos cartões.

**Para o relatório.** O Codex sugere seis peças para as dez páginas; a escolha final é do grupo:

1. uma tabela compacta das perspetivas: população de ajuste, variáveis, métodos, métrica decisiva e limitação;
2. o gráfico de valor (§13.3);
3. a comparação de comportamento a k = 6, com quatro e com cinco inputs (§14.4);
4. a matriz valor × comportamento com o destino de cada célula (§16.2), acompanhada do R² com cinco, seis e sete segmentos;
5. o perfil dos seis segmentos em unidades originais (§17.1);
6. a tabela de decisão: segmento, ação, população histórica, abertos, elegíveis, medida de sucesso e prioridade (§17.2).

Os dendrogramas completos e o SOM de vários painéis ficam no notebook.
