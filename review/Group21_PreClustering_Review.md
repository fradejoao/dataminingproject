# Revisão da preparação para clustering — Grupo 21

*2 de dezembro de 2026; atualizada a 3 de dezembro de 2026, depois de duas rondas de revisão independente feitas com o Codex, a última das quais deu luz verde à Parte B, e de novo no mesmo dia com os sinais de negócio da §5 (fim da secção 2). A Parte A foi revista e reescrita com o Claude (Anthropic) a partir da primeira versão preparada com o Codex. Ao fim do dia foi acrescentada a Parte B (secção 10), implementada com o Claude a partir do plano acordado com o Codex. A 4 de dezembro, o Codex reviu os resultados da Parte B; as correções estão na secção 11. A 14 de dezembro, uma revisão de fecho do conteúdo, feita com um modelo mais antigo do Codex e verificada ponto a ponto, deu os ajustes da secção 12. No mesmo dia, uma prova de esforço do mesmo modelo, juntada ao nosso próprio levantamento das famílias de clustering, das técnicas fora da matéria e da simplicidade do código, deu os acrescentos da secção 13. Uma verificação final dessas alterações, também a 14 de dezembro, deu os acertos da secção 14.*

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
  - 1.453 contratos adormecidos (mais de 90 dias registados desde o último swipe; a data concorda em 1.439 e é uma verificação independente em 1.249), a quem o export atribui receita até à data de referência (um terço da soma das receitas mensais dos contratos aparentemente abertos com receita registada). Em 215, a contagem de visitas do último período também não mostra visitas; nos outros 1.238 mostra entre uma e cinco (secção 12). Só a faturação e os registos de acesso da ACDC dizem se pagam e se vêm;
  - 29,8% de fins precoces entre os membros com pelo menos 90 dias de seguimento;
  - uma onda de 1.731 entradas no fim de 2023;
  - uma antiguidade que é só um limite inferior para os 575 membros que começam no primeiro dia dos dados.

  Ver o fim da secção 2.
- **Parte B (secção 10).** Seis segmentos finais, que resultam da fusão de quatro segmentos de valor com seis de comportamento: Core desk users (5.344), Short-stay light users (4.838), Established high spenders (1.596), Dormant long-standing (1.415), Guest hosts (1.043) e Event organisers (764). Os perfis de serviços personalizam as ofertas dentro de cada segmento. O Codex reviu estes resultados a 4 de dezembro (secção 11), e a revisão de fecho de 14 de dezembro confirmou-os com ajustes (secção 12). Uma prova de esforço no mesmo dia (secção 13) acrescentou as famílias de clustering que faltavam e a comparação com o K-means direto, sem mudar os segmentos, e a verificação final (secção 14) confirmou-a com acertos de redação.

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

Duas definições: um membro **adormecido** tem o contrato aberto a 2024-01-01 e regista mais de 90 dias desde o último swipe (a secção 12 explica porque é que a definição fala do swipe e não de visitas); um **fim precoce** é um primeiro fim registado nos primeiros 90 dias. O que a §5 mostra:

- **Adormecidos.** São 1.453, com o último swipe há uma mediana de 191 dias. A receita registada cobre 23–27 meses do preço do plano, contra 19–21 meses até à última visita: o export atribui-lhes receita até à data de referência. Juntos valem um terço da soma das receitas mensais dos contratos aparentemente abertos. *(Redação corrigida depois da ronda 2 da Parte B; ver abaixo.)*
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
| Valor | `X_value` (2 inputs); `X_value_alt` (+ renovações) | K-means (Lab 09) e hierárquico Ward (Lab 08); GMM opcional (Lab 11) | Ajustar nos 12.227 de referência e colocar os 2.773 depois |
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
  - o OpenAI Codex, para a primeira versão da preparação, para duas rondas de revisão independente, a 3 de dezembro, para a revisão dos resultados da Parte B, a 4 de dezembro, para a revisão de fecho do conteúdo, a prova de esforço e a verificação final, a 14 de dezembro (um modelo mais antigo do Codex), e para a revisão dos componentes de bónus, a 16 de dezembro (secção 16);
  - o Claude, para a auditoria dos dados, a reescrita da Parte A, a verificação e a aplicação das revisões, a implementação e escrita da Parte B, a revisão final de 14 de dezembro, os componentes de bónus de 16 de dezembro e a aplicação da sua revisão (secções 15 e 16), e o primeiro rascunho dos anexos.

  O fim da §12 e o fim da §18 do notebook têm notas sobre isto.
- O grupo é responsável pelas decisões. Antes da Parte B, convém que cada elemento leia as §2–§6 do notebook e consiga explicar as hipóteses da secção 6 deste documento.

## 9. Ficheiros

- `notebooks/Group21_Clustering_Code.ipynb`: as Partes A e B, executadas (156 células, 65 de código, sem erros nem avisos). Corre a partir da raiz do repositório ou de `notebooks/` em cerca de 140 segundos (a Parte A em cerca de 10), e os ficheiros exportados são idênticos byte a byte nas duas formas.
- `data/processed/preclustering/Group21_PreClustering_Data.zip` (ignorado pelo Git), com 10 tabelas:
  - `member_table`;
  - `matrix_value` e `matrix_value_with_renewals`;
  - `matrix_behavior` e `matrix_behavior_with_inactivity`;
  - `matrix_services`;
  - `scaling_parameters`;
  - `duplicate_copies`;
  - `repair_log` e `repair_log_by_member`.
- `data/processed/clustering/Group21_Segments.csv` (ignorado pelo Git): para cada membro, o segmento de valor, o de comportamento, o perfil de serviços e o segmento final, com 9 flags (13 colunas): referência de valor, colocação de valor sensível, segmento final sensível, combinação sem referência num cenário, aberto em 2024-01-01, adormecido (verificação da faturação), verificar primeiro (os dois sinais de ausência), onboarding (primeiros 90 dias) e elegível para a ação do segmento.
- `README.md`: a secção *Deliverable 2: clustering* descreve as Partes A e B. `requirements.txt`: foram acrescentados `scipy` e, para o SOM, `minisom==2.3.6`.
- `.local/precluster-backup-2026-12-02/`: a primeira versão do notebook, do ZIP e do README.
- `.local/precluster-backup-2026-12-03/`: a versão revista pelo Codex (notebook, ZIP, README e a revisão de 2 de dezembro).
- `review/Group21_PreClustering_Prompt.md`: o pedido de revisão original, sem alterações.

## 10. Parte B: o que foi feito e o que encontrou (3 de dezembro)

A Parte B (§13–§18 do notebook) segue o plano acordado com o Codex na ronda 2 (fim da §12). Nessa versão, de 3 de dezembro, o notebook tinha 131 células (50 de código) e corria de ponta a ponta sem erros nem avisos em cerca de 100 segundos. Os blocos de código da Parte A que não mudaram davam exatamente os mesmos outputs, e as 10 tabelas do ZIP continuavam idênticas byte a byte. Todos os números abaixo vêm dos outputs do notebook e já incluem as revisões das secções 11 e 12.

| Perspetiva | Métodos comparados | Escolha | Porquê |
|---|---|---|---|
| Valor (§13) | K-means e Ward, k de 2 a 8 | K-means, k = 4 | Tirando k = 2, a silhouette e a concordância entre métodos são máximas em k = 4 (ARI 0,778). O K-means é muito mais estável em subamostras (ARI mediano 0,992, contra 0,751 do Ward) |
| Comportamento (§14) | K-means com 4 e 5 inputs, Ward com 5, DBSCAN, SOM | K-means, 5 inputs, k = 6 | É o menor k em que o K-means isola as ausências longas: um segmento de 1.669 membros, 87% adormecidos, que contém os 1.453 adormecidos. Isto assenta nos dias desde o último swipe (secção 12). É estável (0,995). Na grelha do DBSCAN há um grupo denso dominante e nenhum segundo grupo do tamanho de um segmento; com eps = 0,5 e min_samples = 10, 98% dos Event organisers ficam como ruído |
| Serviços (§15) | Average linkage com Jaccard; K-means | Average linkage, só como descrição | Seis perfis: cinco ancorados num serviço e um sem nenhum dos cinco. Dependem da ordem dos empates (ARI mediano 0,71), por isso ficam fora da fusão |
| Fusão (§16) | Ward ponderado pela dimensão; sem pesos; ajustado em todos os membros; três perspetivas | Ward ponderado, valor × comportamento | Seis segmentos com R² 0,652, iguais sem pesos e com o ajuste em todos os membros (ARI 1,000), e quase iguais quando valor, comportamento e fusão são reajustados em subamostras de 80% (ARI mediano 0,996). No mesmo espaço de três blocos, a fusão de três perspetivas ajusta pior (R² 0,463 contra 0,481) |

**Os seis segmentos finais (§17)**

| Segmento | Membros | Retrato | Ação proposta | Alcançáveis agora |
|---|---|---|---|---|
| Core desk users | 5.344 | Uso elevado da franquia do plano (utilização 0,81; mediana de 2,08 visitas por semana), sobretudo flex e hot desk, €190/mês | Teste de upgrade para flex nos membros hot desk que usam pelo menos 90% dos seus dois dias por semana | 136 de 955 abertos, mais 653 só para onboarding |
| Short-stay light users | 4.838 | 1,9 meses e utilização 0,31; 3.860 dos 4.099 seguidos 90 dias (94%; 94,7% dos 4.078 com estado conhecido) acabaram nesse prazo | Onboarding nos primeiros 90 dias, por regra, para os 1.528 recém-chegados de todos os segmentos | 594 de 686 abertos |
| Established high spenders | 1.596 | A maior receita acumulada (mediana de €12.801 registados): €436/mês durante 28,5 meses; sobretudo dedicated desk e private office | Prioridade na renovação e gestor de conta | 486 abertos |
| Dormant long-standing | 1.415 | Uma mediana de 193 dias registados desde o último swipe; 1.373 aparentemente abertos (97,8% dos 1.404 com estado conhecido), 200 deles com os dois sinais de ausência (mais de 90 dias desde o último swipe e nenhuma visita no último período) | Verificar contratos, faturas, recebimentos e registos de acesso dos 1.453 adormecidos, a começar pelos 215 em que os dois sinais de ausência coincidem; depois, perguntar aos que ainda pagam se a morada comercial lhes é útil, antes de um teste de reativação | 1.364, mais 89 adormecidos em Short-stay light users |
| Guest hosts | 1.043 | 2,8 passes de convidado e 4,2 h de salas de reunião por mês, €381/mês | Pacote de anfitrião (passes com horas de sala) | 218 abertos |
| Event organisers | 764 | O maior gasto mensal (€570), com 5,4 h de espaço de eventos por mês; o export não diz que serviço paga a receita acima do preço do plano | Pacote de eventos com reserva antecipada | 119 abertos |

Dos 3.837 membros aparentemente abertos, 2.917 cumprem a regra da ação do seu segmento. Somando a verificação da faturação e o onboarding, que se aplicam a todos os segmentos, as regras abrangem 3.659: 1.453 só pela verificação da faturação, que é uma verificação interna e não um contacto, e 2.206 (57,5% dos abertos) por onboarding ou por uma oferta. 281 podem receber onboarding e uma oferta, e o onboarding vem primeiro. Cada ação tem uma medida de sucesso (secção 11).

**Decisões que o grupo tem de saber defender**

- **Seis segmentos e não cinco.** A árvore da fusão, sozinha, sugere cinco, porque o maior salto de custo é o de cinco para quatro. Ficámos com seis porque a passagem de seis para cinco juntaria Guest hosts e Established high spenders, que pedem ofertas diferentes. Com sete, o R² subiria de 0,652 para 0,685 e os Core desk users dividir-se-iam por antiguidade, mas a maioria dos abertos de cada lado entrou no fim de 2023 (294 de 458, 64%, e 467 de 497, 94%): a divisão separa histórias diferentes, mas ainda não justifica outra campanha.
- **Comportamento com k = 6, apesar de uma silhouette mais baixa** (0,385, contra 0,452 em k = 4): é o menor k que separa os adormecidos. Com quatro inputs, os adormecidos ficam num segmento de 6.179 membros, só 23,5% deles adormecidos.
- **É a regra, e não o segmento, que decide quem contactar.** A verificação da faturação abrange os 1.453 adormecidos, incluindo os 89 que estão em Short-stay light users. O onboarding abrange os 1.528 que entraram há menos de 90 dias, em qualquer segmento.
- **Os 94% de fins precoces dos Short-stay light users (3.860 de 4.099; 94,7% dos 4.078 com estado conhecido) são em parte construídos**, porque a antiguidade é um input. O termo de comparação é o da Parte A: 3.963 dos 13.292 membros seguidos 90 dias (29,8%), uma taxa global que inclui estes membros.
- **Os testes estatísticos usam só descritores que ficaram fora do modelo**, fixados antes de ver os segmentos e com correção de Holm. Só o grupo de país difere (V de Cramér 0,156): é uma associação descritiva, que a composição por plano, sozinha, não reproduz (permutação do país dentro do plano, exploratória: p = 0,001). Para o tipo de conta e a idade, os testes não dão evidência de diferença relevante. Testar os inputs seria circular.
- **A colocação de 512 membros com receita imputada (18,5%) é frágil:** mudariam de segmento de valor com outra estimativa plausível. Levados até ao segmento final (§16.4), 300 mantêm-no sempre, 166 mudam para outro segmento e 47 caem na única combinação sem membros de referência (um membro está nos dois casos): 212 membros, 40 deles abertos. Ficam assinalados à parte no ficheiro dos segmentos.

**O que a Parte B acrescenta aos sinais da Parte A**

- **O tratamento de correio distingue os adormecidos; a arrumação não.** 55,1% dos 1.453 adormecidos usam correio, contra 37,6% dos outros abertos com a mesma composição por plano; na arrumação, 30,3% contra 32,3%. O contraste é maior no flex (54,1% contra 13,4% no correio) e inverte-se no dedicated desk. Um contrato mantido pela morada comercial explicaria um contrato aberto sem visitas, mas as flags não têm datas: só a faturação, registos datados ou uma pergunta ao membro o confirmam. Antes de propor um plano de correio sem secretária, convém perguntar-lhes se a morada ainda lhes é útil.
- **Os Guest hosts parecem ser de dois tipos** (mapa SOM, §14.6), um contraste exploratório tirado de um só mapa cortado ao meio. Os 425 da metade de menor utilização (à esquerda, com a orientação agora fixada no código) vêm pouco (utilização 0,35), mas usam 7,3 h de salas e 3,5 passes por mês. Os 614 da metade de maior utilização usam a secretária (0,78) e recebem menos convidados (2,2 passes por mês).
- **Na grelha do DBSCAN, o espaço de comportamento parece um núcleo denso com uma cauda esparsa de utilizadores intensivos.** Nenhuma regulação separa os segmentos principais como grupos densos, por isso as fronteiras atravessam regiões densas. Isto ajuda a explicar as silhouettes moderadas e as diferenças entre K-means e Ward.
- **O país está associado aos segmentos.** Os membros dos seis países estrangeiros nomeados são 45,0% dos Established high spenders, contra 17,5–22,5% dos Core desk users e dos Short-stay light users. A associação pode orientar onde testar ofertas, mas não mede o retorno de uma campanha internacional.

**Correção de numeração.** Segundo os nomes dos ficheiros dos labs, o Lab 08 é o do clustering hierárquico e o Lab 09 o do K-means. A célula 0, as §13 e §15 e a tabela da secção 7 usam agora esta numeração.

**Revisto.** O Codex reviu os resultados a 4 de dezembro e deu luz verde para o relatório; a revisão de fecho do conteúdo, a 14 de dezembro, pediu mais ajustes. As secções 11 e 12 registam as correções; esta secção já as inclui. A tabela dos métodos é a de 3 de dezembro: as famílias acrescentadas depois (as quatro linkages, a mistura gaussiana, o mean shift, o HDBSCAN e o K-means direto) estão na secção 13.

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
- **O alcance das ações (§17.2).** As regras abrangem 3.659 dos 3.837 abertos (1.453 só pela verificação interna da faturação e 2.206 por onboarding ou por uma oferta; secção 12). Ficam de fora 178, sobretudo Core desk users que não são recém-chegados nem estão perto do limite do plano (166). Há 281 membros que podem receber onboarding e uma oferta: 94 de flex, 101 de anfitrião e 86 de eventos.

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

**Execução.** Nessa versão, o notebook tinha 134 células (51 de código) e corria em cerca de 100 segundos, sem erros nem avisos, a partir da raiz ou de `notebooks/`. As 40 células de código que não mudaram desde o commit 79acb11 dão outputs idênticos, imagens incluídas, e as 10 tabelas do ZIP continuam idênticas byte a byte.

**Confirmação do Codex (4 de dezembro, à tarde).** O Codex reexecutou o notebook a partir da raiz e de `notebooks/`, sem erros. O CSV dos segmentos e as 10 tabelas do ZIP saíram idênticos byte a byte, e cada membro manteve o seu segmento. Apontou dois detalhes, já corrigidos:

- os 49 membros de plano desconhecido contavam no denominador da composição por plano (§14.3 e §17.1), mas a coluna estava escondida, e nos Established high spenders as colunas visíveis somavam 98,31%; agora a coluna aparece e cada linha soma 100%;
- a §18 já não diz que os 1.731 membros da onda do fim de 2023 *vão* mudar de segmento, mas que *podem* mudar à medida que a antiguidade aumenta: uma fotografia numa data não mostra migrações.

Para o relatório, o Codex sugere três mensagens:

- **a defesa do k:** passar de cinco para seis separa Guest hosts de Established high spenders, que pedem ofertas diferentes; o sétimo segmento melhora o ajuste, mas divide os Core desk users em dois grupos cujos abertos são sobretudo recém-chegados, para quem a ação continua a ser o acolhimento;
- **a receita imputada pesa sobretudo nos Event organisers:** 127 dos 152 com receita imputada (84%) têm o segmento final sensível, e é aí que confirmar a faturação vale mais antes de personalizar uma oferta;
- **a cobertura proposta:** as regras abrangem 95,4% dos abertos (3.659 de 3.837), e a eficácia mede-se depois pelos indicadores dos cartões. A revisão de 14 de dezembro pede que esta percentagem não apareça sozinha: 1.453 desses membros só passam pela verificação interna da faturação (secção 12).

**Para o relatório.** O Codex sugere seis peças para as dez páginas; a escolha final é do grupo:

1. uma tabela compacta das perspetivas: população de ajuste, variáveis, métodos, métrica decisiva e limitação;
2. o gráfico de valor (§13.3);
3. a comparação de comportamento a k = 6, com quatro e com cinco inputs (§14.4);
4. a matriz valor × comportamento com o destino de cada célula (§16.2), acompanhada do R² com cinco, seis e sete segmentos;
5. o perfil dos seis segmentos em unidades originais (§17.1);
6. a tabela de decisão: segmento, ação, população histórica, abertos, elegíveis, medida de sucesso e prioridade (§17.2).

Os dendrogramas completos e o SOM de vários painéis ficam no notebook.

## 12. Revisão de fecho do conteúdo (14 de dezembro)

Um modelo mais antigo do Codex reviu o commit ff30fb6 só em leitura, contra os critérios do enunciado, e respondeu "sim, com ajustes": cinco pontos, um deles bloqueante, e vários pontos menores. Antes de mudar o notebook, recalculámos no nosso kernel todos os números da revisão; o script que a acompanhava foi lido, mas não executado. Todos os pontos se confirmaram. Os seis segmentos, os seus tamanhos e as escolhas de método não mudaram.

**Os cinco pontos**

| Ponto | O que a revisão apontou | O que verificámos | O que mudou no notebook |
|---|---|---|---|
| P1 (bloqueante) | Nos adormecidos, a inatividade e a contagem de visitas do último período contradizem-se | 1.238 dos 1.453 adormecidos registam 1 a 5 visitas no último período (utilização mediana 0,05); 215 não registam nenhuma (200 em Dormant long-standing e 15 em Short-stay light users). 1.225 dos 1.238 têm um swipe válido há mais de 90 dias (nem sempre uma verificação independente: secção 14), e nenhum está entre os 159 com mais visitas no período do que no total. Acrescentámos uma verificação: 938 dos 941 membros com fim registado e último swipe mais de 61 dias antes desse fim também têm visitas no último período. Essa contagem não cobre, portanto, os últimos 61 dias, e o export não diz que dias cobre | §3 e §5: o swipe é a única prova datada de ausência, e há dois sinais. A §5 imprime os dois grupos e a receita: os 1.453 valem 33,1% da soma das receitas mensais dos abertos com receita registada (1.082 membros com receita), os 215 só 4,6% (159). Nova §16.5. As definições e os perfis passam a falar do último swipe (§5, §12, §14, §17, §18). O CSV ganha uma coluna com os 215 |
| P2 | A cobertura, os contactos e a receita estavam misturados | Os 3.659 abertos abrangidos são 1.453 que só passam pela verificação interna da faturação e 2.206 (57,5% dos abertos) que recebem onboarding ou uma oferta | Os cartões, o gráfico de alcance e a §18 separam os dois números |
| P3 | O denominador dos fins precoces | 125 dos 13.292 membros seguidos 90 dias têm estado desconhecido (146 em toda a base): 29,8% dos 13.292, ou 30,1% dos 13.167 com estado conhecido; nos Short-stay light users, 94,2% dos 4.099 ou 94,7% dos 4.078 (21 de estado desconhecido). 34 fins caem no próprio dia 90 (a definição é estrita). Os 27,5% sobre todos os membros são mais baixos porque os recém-chegados ainda não completaram 90 dias (159 deles já têm um fim precoce) | A §5 imprime as duas bases e os fins no dia 90; a §17.1 dá as duas percentagens |
| P4 | A descrição do Ward | Confirmado: o varrimento compara o K-means com 4 e 5 inputs e o Ward só com 5 | A §18, o README e este registo dizem "K-means com 4 e 5 inputs, Ward com 5" |
| P5 | Os abertos não são o retrato histórico do segmento | Antiguidade mediana de todos os membros e dos abertos: Core desk users 10,6 e 1,7 meses; Event organisers 15,5 e 2,2; Guest hosts 19,0 e 15,1; Established high spenders 28,5 e 36,0. Abertos nos primeiros 90 dias: 87% nos Short-stay light users, 78% nos Core desk users, 72% nos Event organisers e 46% nos Guest hosts | A §17.2 tem uma tabela dos abertos por segmento (com as renovações registadas dos elegíveis e os abertos com segmento sensível à receita), e os cartões dizem quem são os abertos. Nos Event organisers, 86 dos 119 abertos recebem primeiro o onboarding, e o segmento de 14 depende da receita |

**A nova §16.5: quanto dependem os segmentos da data do último swipe?** Reajusta o comportamento e a fusão com cada leitura dos 1.238 membros em que os dois sinais discordam:

| Leitura dos 1.238 | ARI do comportamento | Segmento de comportamento com os adormecidos | ARI final | Mesmo segmento final |
|---|---|---|---|---|
| Confiar no swipe (utilização 0) | 0,984 | 1.615 membros | 0,996 | 99,8% |
| Confiar na contagem (61 dias desde a última visita) | 0,771 | 6.567 membros | 0,932 | 95,6% |

- Se a contagem estiver certa, o segmento Long absence dilui-se no dos Light users, e o argumento para seis segmentos de comportamento (§14.1) deixa de se aplicar.
- Os segmentos finais mexem menos. Os 1.415 Dormant long-standing continuam juntos, mas o segmento passa a ter 1.818 membros: recebe 403 membros antigos que usam pouco o plano (333 Established high spenders, 69 Core desk users e um Guest host; nenhum adormecido). Pela regra original, os adormecidos passam de 96% para 75% desse segmento; a secção 13 corrige esta leitura.
- O que depende mesmo de qual campo está certo é quantos contratos a verificação da faturação vai encontrar adormecidos: 1.453 e um terço da receita dos abertos, ou 215 e 4,6%. O export não diz qual, por isso a verificação cobre os 1.453, a começar pelos 215 (secção 14).

**Pontos menores, todos aplicados**

- **SOM espelhado.** Confirmado: o mapa saiu espelhado também no nosso kernel, porque os sinais dos componentes principais com que a MiniSom inicia o mapa são arbitrários. A orientação passou a ser fixada no código (linhas no sentido de mais ausência, colunas no de mais utilização). Isto reproduz o mapa do commit; o erro de quantização (0,365), o erro topográfico (0,071) e o ARI (0,651) não mudam. As metades dos Guest hosts são descritas pela utilização.
- **Gráfico de valor (§13.3).** As duas caixas de baixo sobrepunham-se; foram afastadas.
- **§8, §9 e início da Parte B.** A redação sobre o Ward, o Jaccard, o GMM e o one-hot ficou mais precisa, e diz-se que os dois métodos de serviços são avaliados com a silhouette na distância de Jaccard. O DBSCAN é usado só no comportamento; no valor, os extremos verificam-se na §13.5.
- **§6.** Os dadores do KNN para a receita são 12.234: os 12.227 de referência, 5 recuperados das cópias e 2 com antiguidade derivada da receita. Os p-valores de Mann–Whitney ficam como exploratórios.
- **§12 e §17.4.** Na §12, "testes fixados aqui, antes de qualquer clustering" substitui "pré-registados". Na §17.4, a razão para não testar os inputs cita a inferência seletiva (Chen e Witten, 2023).
- **§17.5.** A profundidade da árvore era comparada no conjunto de teste. Agora fica fixada em quatro por legibilidade, e o custo dessa escolha é medido por validação cruzada nos membros de treino (82,5% com três níveis, 88,1% com quatro e 92,4% com cinco). O conjunto de teste dá a fidelidade da árvore escolhida (89,0%; redação corrigida na secção 13).
- **§17.4.** Sem os 415 membros de país desconhecido, o V de Cramér do país é 0,159 (14.585 membros), contra 0,156 com eles.

**A revisão final, depois de aplicar estes pontos,** encontrou mais quatro problemas, já corrigidos:

- algumas definições e perfis ainda diziam "sem visita" onde o dado é o último swipe;
- a primeira versão da §16.5 dizia que os 89 adormecidos dos Short-stay light users passavam para Core desk users. Na verdade, ficam no seu segmento; os 89 que mudam são outros membros (light users com utilização mais alta), e os dois números coincidiam por acaso. A célula imprime agora quem entra em cada segmento e confirma com um `assert` que nenhum dos 403 está adormecido;
- a §16.5 remetia para a §14.2 em vez da §14.1;
- o cartão dos Core desk users não dizia que 653 abertos recebem só o onboarding.

Também passaram a duas linhas os títulos de dois gráficos que eram demasiado longos. Os títulos dos mapas de calor dizem agora que as linhas somam 100% antes do arredondamento.

**O que não aplicámos**

- Não corremos o Ward com quatro inputs; corrigimos a descrição. O K-means com quatro inputs já mostra que os adormecidos não se separam sem a inatividade (um máximo de 38,5% até k = 10).
- O `requirements.txt` fica como está: o README lista as versões testadas.
- A fidelização entra no relatório. A revisão pede, nas recomendações estratégicas, um benefício de fidelização e uma medida por segmento; o notebook dá a base (a tabela dos abertos e as medidas de sucesso dos cartões).

**Execução.** O notebook tem agora 137 células (52 de código) e corre em cerca de 105–110 segundos, sem erros nem avisos, a partir da raiz e de `notebooks/`. O CSV e o ZIP saem idênticos byte a byte nas duas formas; só o gráfico de valor difere, em menos de 150 píxeis e de forma invisível (arredondamentos da álgebra linear na posição dos centróides). As 37 células de código que não mudaram desde o ff30fb6 dão outputs idênticos, imagens incluídas. Numa delas, o texto impresso saiu partido em dois pedaços com o mesmo conteúdo, que juntámos como o Jupyter faz ao mostrá-los. As 10 tabelas do ZIP são idênticas byte a byte. No CSV dos segmentos, as 12 colunas antigas mantêm os valores, e a nova coluna, `billing check first (both absence signals)`, assinala os 215. Uma verificação automática confirmou que cada número dos textos alterados aparece nos outputs.

**Para o relatório.** São sugestões da revisão; a escolha final é do grupo.

- Dez páginas de conteúdo: Executive Summary 1, Introduction 1, Methodology 2, Results & Validation 3,5, Strategic Recommendations 2 e Conclusion 0,5.
- Sete peças: as seis da secção 11 e uma tabela compacta dos testes da §17.4 (n, estatística, efeito e p ajustado; a permutação numa nota). Na peça 3 (comportamento com k = 6), uma linha para os 215. Na peça 4, dizer que os R² são dos 12.227, embora as contagens da matriz incluam todos os membros.
- Levar para o PDF as duas leituras da inatividade (§16.5), os 212 membros com segmento final sensível à receita e o limite da árvore nos Guest hosts (93 de 313). A cobertura deve aparecer com a divisão entre 1.453 e 2.206, e não só com os 95,4%.
- Confirmar no Moodle o modelo do relatório e o limite de páginas. Os três anexos (AI Usage, Contribution e Responsibility) ficam fora das dez páginas, e o AI Usage Statement deve incluir esta revisão.
- Bónus: só depois do relatório e dos anexos. Com 8–12 horas disponíveis, fuzzy c-means sobre os blocos ponderados, comparado com uma solução rígida no mesmo espaço e com o mesmo k.

## 13. Prova de esforço (14 de dezembro)

Depois da revisão de fecho, o mesmo modelo do Codex fez uma prova de esforço do notebook, só em leitura. Atacou 14 afirmações, respondeu a perguntas difíceis sobre cada critério do enunciado e analisou três preocupações do grupo, que também levantámos por nós: se cobrimos todas as famílias de clustering dadas nas aulas, se usamos técnicas não desenvolvidas em detalhe nos labs e se o código é simples. Juntámos a resposta ao nosso próprio levantamento. Antes de mudar o notebook, recalculámos no nosso kernel os números da prova; o script que a acompanhava foi lido, mas não executado. Os números confirmaram-se, com pequenas diferenças onde as configurações diferem (indicadas abaixo). Nenhuma alteração mudou os seis segmentos: o CSV dos segmentos sai idêntico byte a byte.

**As três preocupações**

| Preocupação | O que encontrámos | O que mudou no notebook |
|---|---|---|
| Todas as famílias de clustering | Faltavam três métodos dados nas aulas: a mistura gaussiana e o mean shift (Lab 11) e o HDBSCAN (sessão 10). O k-medoids (sessão 9) é da família de partição, já coberta pelo K-means | Nova §13.6, com a mistura gaussiana (covariância completa, `n_init = 10`, BIC de 2 a 8 componentes, seguindo a abordagem do Lab 11 com a grelha adaptada) e o mean shift (`estimate_bandwidth` com os quantis 0,03, 0,06 e 0,12, `bin_seeding`) nos dois inputs de valor. HDBSCAN na §14.5 (`min_cluster_size` 150, 300 e 750; `min_samples` 10 e 50). As quatro ligações do Lab 08 comparadas por R² no valor (k = 4) e no comportamento (k = 6). A §8, a introdução da Parte B e a §18 dizem que família se aplica a que perspetiva, e porquê |
| Técnicas não desenvolvidas em detalhe nos labs | ARI, Jaccard, atribuição ótima, subamostragem, testes de significância, Holm, V de Cramér, ε², permutação, Spearman e validação cruzada. O enunciado exige a análise de significância e não limita o trabalho às aulas; a prova recomenda manter todas, com justificação e fontes | Ficam todas. Ao lado delas está a versão das aulas: o R² por input (Lab 10) e as tabelas cruzadas (Lab 09). A §6 dá o efeito (rank-biserial, entre −0,055 e 0,109) junto aos p-valores exploratórios, e a §17.4 a menor frequência esperada (43,2) |
| Código simples | As células mais longas (até 96 linhas) misturavam cálculo, verificações e gráficos | Cinco células divididas em doze, preservando os resultados existentes (as células novas acrescentam diagnósticos): as ferramentas (métodos e gráficos), os nomes finais e a árvore da fusão, a §16.3 (cortes, subamostras e alternativas), os perfis e a impressão digital, e o alcance (regras, tabelas e gráfico) |

**Correções de conteúdo**

- **Recência (§5, §18).** Os 1.453 registam mais de 90 dias desde o último swipe; a data do swipe concorda em 1.439 (uma verificação independente em 1.249: nas outras 190, os dias foram calculados a partir dela; secção 14), e 14 têm uma data impossível (6 depois da data de referência, 8 antes do início). A §5 imprime a verificação, e a regra lê os dias desde o último swipe.
- **§16.5.** Os 403 que entram em Dormant long-standing não "vieram recentemente": 166 estão aparentemente abertos (mediana de 12,5 dias desde o último swipe), 233 têm um primeiro fim registado, antes do qual se mede o intervalo, e 4 têm estado desconhecido. Os 75% usavam a regra original; se a contagem estiver certa, ficam assinalados só 200 dos 1.818 (11,0%), mais 15 nos Short-stay light users. Dos 658 membros que mudam de segmento, 238 estão abertos, e mudam 179 dos 486 Established high spenders abertos (36,8%), 161 deles para o segmento dos adormecidos.
- **Os 89 adormecidos dos Short-stay light users não são recém-chegados.** Têm 12,1 a 17,5 meses de antiguidade (61 em dedicated desk) e vêm do segmento de valor "High spend, short tenure". A §18 dizia o contrário.
- **Recém-chegados em três segmentos, não em quatro.** São maioria nos Short-stay light users, nos Core desk users e nos Event organisers; nos Guest hosts são 46%.
- **Ofertas imediatas.** Depois do onboarding, só 33 Event organisers e 42 membros de hot desk perto do limite podem receber a oferta já (119 e 136 com os recém-chegados). Uma nova tabela da §17.2 dá a primeira ação de cada membro aberto, contado uma vez: verificação da faturação para 1.453 (215 + 1.238), onboarding para 1.528, oferta imediata para 678 (486 + 117 + 42 + 33) e nada para 178, com a receita mensal registada de cada grupo.
- **Árvore (§17.5).** Saiu "o teste é usado uma única vez": numa versão anterior, o mesmo conjunto serviu para comparar profundidades. Fica a fidelidade da árvore escolhida numa divisão dos membros.
- **Permutação (§17.4, §18).** Passa a dizer que nenhum de 999 embaralhamentos atinge o valor observado (p de Monte Carlo = 0,001).
- **A afirmação 6 da prova** ("só com k = 6 o K-means isola as ausências longas") caía tal como a escrevemos no pedido, porque k = 7 também chega aos 87%. O notebook já dizia "o menor k em que o K-means isola as ausências longas" e não mudou.

**O que acrescentámos à análise**

- **K-means direto nos sete inputs (§16.3), a alternativa mais simples à fusão.** Separa melhor (R² 0,673 contra 0,652; silhouette 0,358 contra 0,337) e coincide com os seis segmentos em 91,2% dos membros (ARI 0,827). Mas é menos estável nas mesmas 20 subamostras (ARI mediano 0,954 contra 0,996) e parte os Guest hosts: 256 passam para o grupo dos Established high spenders, e o grupo mais próximo dos Guest hosts tem um Jaccard mediano de 0,726. Com 50 inicializações em vez das 10 usadas nos K-means de valor, de comportamento e na comparação direta, como na prova, o direto chega a 0,970 e 0,813: a diferença diminui, mas mantém-se. Depois da verificação final (secção 14), o notebook mostra as duas versões.
- **Outras combinações (§16.3).** Com três segmentos de valor, a fusão é um pouco mais compacta (silhouette 0,346) e igualmente estável na mediana (0,995), mas a pior subamostra desce a 0,904, e o segmento de gasto alto e pouca antiguidade reparte-se pelos outros três. Com quatro ou sete segmentos de comportamento, a fusão separa menos (0,313) ou não melhora (0,335).
- **Jaccard por segmento nas subamostras (§16.3).** A mediana mais baixa é de 0,990 (Guest hosts), e o valor mais baixo numa subamostra é de 0,970, ambos arredondados a três casas.
- **R² por input e silhouette por segmento (§17.1).** As horas de eventos (0,786) e os dias desde o último swipe (0,731) são os inputs que mais separam os seis segmentos; as horas de salas, os que menos (0,459). Os Guest hosts têm a fronteira mais difusa (silhouette 0,088; 265 dos 810 membros de referência com silhouette negativa), mas são estáveis.
- **Regra de prioridade dos serviços (§15.3).** O primeiro serviço usado, pela ordem arrumação, correio, cabines, passes de dia e impressão, reproduz o perfil de 14.947 dos 15.000 membros (99,65%).

**O que não aplicámos, e porquê**

- **k-medoids.** É da família de partição, já coberta pelo K-means. A prova correu-o nos 32 padrões de serviços (Jaccard, seis medoids) e não ganhou ao average linkage (silhouette mediana 0,633 contra 0,653); mostra os mesmos empates que a §15 já trata.
- **Ward sem pesos (Lab 10) no lugar do Ward com pesos.** Dá os mesmos seis segmentos, mas outra árvore: o ARI entre as duas versões é de 0,288, 0,819, 1, 0,819 e 0,660 para k = 4 a 8. Trocar mudaria as alternativas de cinco e sete segmentos, que sustentam a escolha do k. Fica o Ward com pesos, comparado com o sem pesos na §16.3.
- **Renovações por antiguidade (ponto E3 da prova).** Os números da prova confirmam-se, mas o export não diz o que conta `n_renewals` (por exemplo, 52 dos 94 Core desk users elegíveis com menos de três meses de antiguidade já têm uma renovação registada). Por isso não entram no notebook; podem entrar no relatório como sinal histórico, com essa ressalva.
- **Dividir as células da Parte A (reparações e KNN).** A Parte A está validada byte a byte desde a terceira ronda; dividi-la só mudaria a numeração.
- **As configurações da prova.** No mean shift e na mistura gaussiana seguimos a abordagem do Lab 11 (largura estimada com todos os membros de referência; covariância completa e 10 inicializações), por isso os números diferem um pouco dos da prova. O mean shift dá 22, 13 e 6 grupos (a prova, com uma amostra de 2.000 membros, deu 21, 13 e 7), e o BIC da mistura desce até às oito componentes nas duas versões.

**Execução.** O notebook tem agora 156 células (65 de código) e corre em cerca de 135 segundos, sem erros nem avisos, a partir da raiz e de `notebooks/`. As 41 células de código que não mudaram dão os mesmos outputs. A única diferença está no gráfico de dispersão do valor, que varia em menos de 90 dos 648.271 píxeis (diferença máxima de 3 em 765) entre quaisquer duas execuções. Todos os outros gráficos, incluindo os das células divididas, são idênticos byte a byte. O CSV dos segmentos e as 10 tabelas do ZIP também são idênticos byte a byte. Uma verificação automática confirmou que cada número dos textos alterados aparece nos outputs.

**Para o relatório.** São sugestões da prova; a escolha final é do grupo.

- A prova estima o notebook em 4,5–4,8 em 5 antes destas correções e 4,8–5,0 depois. O relatório fica em 44–49 em 55, ou 49–53 com a comparação direta, os inputs quantificados, a leitura honesta da recência e uma fidelização executável. É uma estimativa subjetiva, sem grelha oficial.
- Oito peças possíveis:
  - um quadro executivo dos seis segmentos (dimensão, abertos, necessidade e primeira ação);
  - a preparação;
  - as escolhas por perspetiva;
  - o mapa valor × comportamento;
  - a validação da fusão (5, 6 e 7 segmentos, o K-means direto e o cenário dos 61 dias);
  - os perfis com o R² por input;
  - o alcance por primeira ação, com a receita registada;
  - um quadro de fidelização (benefício, elegíveis, indicador e prazo).
- **Pilotos.** Numa aproximação da prova (2,8/√N, a 5% e com potência de 80%), com 33 ou 42 membros só se detetam diferenças de 43 a 49 pontos percentuais, e com 119 ou 136 de cerca de 24 a 26. Os primeiros testes medem a adesão e o funcionamento, e juntam membros à medida que se qualificam (o notebook já o diz).
- **País.** A associação com o grupo de país (V = 0,156) sugere oferecer o onboarding em mais de uma língua e medir a sua conclusão; o país não diz qual é a língua preferida.
- **Fontes para as técnicas fora dos labs:**
  - a documentação do scikit-learn (ARI, silhouette, validação cruzada);
  - a do SciPy (atribuição ótima, Jaccard, linkage, χ², Kruskal–Wallis, Mann–Whitney, permutação, Spearman);
  - a do statsmodels (Holm);
  - Hennig (clusterboot), para a estabilidade por subamostras.
- **Oral.** As três perguntas mais difíceis, segundo a prova:
  - "porque não o K-means direto?";
  - "como é estável, se 179 dos 486 Established abertos mudam?";
  - "os 89 são recém-chegados?" (não são).

  A secção 8 da prova tem respostas curtas para 12 perguntas.

## 14. Verificação final (14 de dezembro)

O mesmo modelo do Codex verificou as alterações da secção 13, só em leitura, a partir de um pedido escrito por nós. Correu o notebook do zero a partir da raiz e de `notebooks/` (136 e 133 segundos, sem erros) e confirmou que os 15.000 membros mantêm os seis segmentos e que as 10 tabelas do ZIP são idênticas. A resposta foi "sim, com ajustes": fechar a escolha dos modelos, manter os seis segmentos, corrigir a redação e passar ao relatório. Recalculámos no nosso kernel todos os números da verificação, e todos se confirmaram; o script que a acompanhava foi lido, mas não executado.

**O que corrigimos**

| Ponto | O que a verificação encontrou | O que mudou |
|---|---|---|
| R² por input (§17.1) | A coluna da perspetiva usava os 15.000 membros no comportamento, e a final os 12.227 de referência. Nos mesmos membros, a frase "todos os inputs separam melhor os segmentos da sua perspetiva" cai: os passes de convidados separam um pouco melhor nos seis segmentos (0,676 contra 0,674), e as horas de eventos empatam (0,786) | As duas colunas usam os 12.227 de referência. A leitura diz que a perda recai sobretudo nas horas de salas, na receita e na antiguidade |
| Populações da §16.3 | O R² e a silhouette usam os 12.227 de referência, mas o ARI usa os 15.000 (o do direto é 0,827, e 0,830 nas referências) | O título da tabela diz as duas populações. O texto diz que o direto tem o maior R² entre as soluções de seis segmentos (o corte em sete tem mais) e a melhor silhouette de todas |
| K-means direto com 50 inicializações | A verificação aceita as 10 inicializações, mas recomenda mostrar também as 50 | O notebook mostra as duas versões: com 50, o ARI mediano é 0,970 e o Jaccard do grupo mais próximo dos Guest hosts é 0,813, ainda abaixo da fusão (0,996 e 0,990). O Jaccard por grupo reutiliza os reajustes já feitos, em vez de os repetir |
| Recência | Algumas frases da Parte A e da §16.5 ainda diziam que todos os 1.453 têm um último swipe datado há mais de 90 dias. A regra usa o campo de recência tratado: em 190 dos 1.453, os dias foram calculados a partir da data (placeholder 999), por isso a data só é uma verificação independente para 1.249 dos 1.439. "Os dois campos não podem ser ambos exatos" só é verdade se a contagem cobrir os últimos 61 dias, o que os 938 de 941 tornam duvidoso | A §5 imprime a divisão (190, 1.249 e 14 datas impossíveis), e a §18 e o README dizem que a data só é uma verificação independente em 1.249. As definições falam dos dias registados desde o último swipe. A §16.5 explica que o cenário fixa exatamente 61 dias, sob essa hipótese, e o output chama aos 75% "flags originais". O texto lembra que a verificação cobre os 1.453 em qualquer leitura, a começar pelos 215 |
| Conclusões absolutas | "Não há um número natural de grupos" (§13.6 e §18) diz mais do que os métodos testados mostram. O K-means e o Ward têm perfis semelhantes com fronteiras diferentes, e não "os mesmos segmentos". A maior estabilidade do K-means só foi medida contra o Ward | A redação fica limitada às configurações testadas, nas células, na §18 e no README |
| Universos | Os 89 adormecidos dos Short-stay light users são 89 dos 115 membros da combinação High spend, short tenure × Long absence. Os 193 dias são a mediana do segmento inteiro (194 nos 1.373 abertos). Há 202 abertos com zero visitas nos Dormant long-standing, mas só 200 têm os dois sinais: 2 só têm a recência imputada. "No limite" do plano quer dizer usar pelo menos 90% da franquia | Um print novo dá os 115, e a leitura do mapa (§16.2) diz que incluem os 89. O cartão dos Dormant long-standing e a §18 dizem os universos, e "at the limit" passa a "near the limit" ou "at least 90% of their allowance" |
| Arredondamentos | "No máximo 38%" era 38,46%; "nenhum acima de 22,2%" era 22,21%; "pelo menos 0,990" e "nunca abaixo de 0,970" eram 0,98975 e 0,96999 | "Um máximo de 38,5%", "cerca de 22%" e "a mediana mais baixa é 0,990" |
| Pormenores de método | Ver a lista abaixo da tabela | Frases corrigidas nas células respetivas e na §18. O HDBSCAN imprime também a parte dos Guest hosts que fica como ruído (99,1–100%) |
| Registo e README | O README incluía a Parte A inteira nas células inalteradas, e a secção 13 falava em divisões "sem mudar nenhum output", embora haja tabelas novas. A tabela de métodos da secção 10 é anterior às famílias novas | O README diz que os ficheiros da Parte A e o dos segmentos são idênticos e que as células cujo código não mudou dão os mesmos outputs. A secção 13 diz "preservando os resultados existentes", a secção 10 indica que a tabela é de 3 de dezembro, e "técnicas que as aulas não deram" passa a "técnicas não desenvolvidas em detalhe nos labs". As frases das secções 1, 10, 12 e 13 sobre a recência e a verificação seguem as do notebook |

Os pormenores de método corrigidos:

- o mean shift com `bin_seeding` move sementes, e não cada membro;
- o complete linkage não é "mais equilibrado", porque o average tem um grupo máximo menor;
- a frase sobre "membros extremos" nas linkages não tinha medida que a sustentasse;
- o R² não cresce sempre com k em ajustes independentes;
- a Parte A deixa três perspetivas com matrizes alternativas, e não três matrizes;
- o índice de Jaccard da estabilidade compara conjuntos de membros e é diferente da distância de Jaccard dos serviços;
- a permutação assume que os membros de um plano são permutáveis;
- a árvore explica os rótulos, e não a resposta às ofertas;
- a elegibilidade dos 281 que começam pelo onboarding volta a ser verificada quando este acaba.

**Uma descoberta para o relatório.** Dos 486 Established high spenders abertos, os 179 que mudam de segmento no cenário dos 61 dias valem 43,8% da receita mensal histórica dos que têm receita de referência (134 dos 387); restam 307 no segmento. O notebook imprime agora este número na §16.5. É um bom argumento para verificar os dados antes da campanha de renovação, mas não é receita em risco.

**O que não aplicámos**

- **A grelha da mistura gaussiana não foi alargada.** Num ensaio da verificação, nove componentes tiveram o BIC mais baixo, o que também pode depender de soluções locais. A pergunta da §13.6 é se os métodos apoiam quatro grupos, e não qual é o melhor GMM.
- **A comparação das 120 ordens possíveis da regra dos serviços fica de fora.** A escolhida é a única com 53 erros, e a segunda tem 595. O notebook não diz que a ordem é a melhor, só que foi lida dos perfis.
- **O χ² do plano contra a receita desconhecida, na §6, não ganhou a frequência esperada mínima.** Seria 9,0 (49 membros de plano desconhecido × 18,4% de receita desconhecida). É um teste exploratório, fora da família corrigida pelo Holm.
- **A comparação byte a byte com a versão intermédia de 137 células não foi feita pela verificação,** porque essa cópia não estava guardada. Nós fizemo-la na secção 13.

**Execução.** O notebook continua com 156 células (65 de código) e corre do zero sem erros nem avisos: 141 segundos numa execução isolada, e cerca de 162 segundos em cada uma das duas execuções em simultâneo, a partir da raiz e de `notebooks/`. Mudaram sete células de código, para imprimir os números novos ou comparar a mesma população (§5, §14.5, §16.3, §16.5, §17.1 e duas da §17.2). As outras 58 dão os mesmos outputs que a versão da secção 13; nesta execução, até o gráfico de dispersão do valor saiu igual byte a byte (entre execuções, varia em menos de 90 dos 648.271 píxeis). O CSV dos segmentos e as 10 tabelas do ZIP são idênticos byte a byte. Uma verificação automática confirmou que cada número dos textos alterados aparece nos outputs.

**Estimativa da verificação.** O notebook vale 4,6–4,9 em 5 antes destes acertos e 4,8–5,0 depois. O potencial do relatório é de 48–52 em 55, ou 50–54 depois, consoante a qualidade do PDF. É uma estimativa subjetiva, sem grelha oficial.

**Para o relatório.** A verificação recomenda não acrescentar mais algoritmos e concentrar o esforço no relatório: cerca de 10 a 13 horas para uma primeira versão completa, com revisão.

- **Executive Summary:** um quadro com os seis perfis, os abertos, a primeira ação e o benefício para quem continua.
- **Results & Validation:**
  - 5, 6 e 7 segmentos e o K-means direto;
  - o mapa valor × comportamento;
  - o R² por input;
  - os testes nas variáveis fora das distâncias;
  - o cenário dos 61 dias;
  - a sobreposição dos Guest hosts.
- **Strategic Recommendations:**
  - separar a verificação dos 1.453, o contacto dos 2.206, a oferta imediata dos 678 e o público que depende dos dados (os 179 Established);
  - para cada perfil, dar o benefício, a elegibilidade, o grupo de controlo, o prazo e o indicador.
- **Figuras:**
  - o mapa 4 × 6 em largura total, com a nota de que os 115 da combinação não são os 89 adormecidos;
  - a matriz dos perfis com menos colunas;
  - se faltar espaço, a tabela da primeira ação em vez do gráfico de alcance.
- **Métodos:** citar as fontes junto a cada método e distinguir o que é implementação própria do que são funções de bibliotecas.
- **Oral:** a verificação tem 12 perguntas novas com respostas curtas, por exemplo:
  - "porque anunciam 12.227 membros e mostram um ARI de 0,827?";
  - "a fusão perde informação em todas as variáveis?";
  - "e se o direto só for menos estável por causa das 10 inicializações?".

  A lista completa ficou na resposta do Codex.

## 15. Componentes de bónus (16 de dezembro)

O enunciado permite até duas opções de bónus. Cada uma vale até 10% da nota da entrega e só conta se a entrega principal passar. Escolhemos o fuzzy clustering (opção 2) e o dendrograma interativo multi-perspetiva (opção 6). A modelação do impacto financeiro ficou de fora, porque exigiria custos e taxas de resposta que o conjunto de dados não tem.

**Fuzzy c-means.** O notebook é `notebooks/Group21_Bonus_FuzzyClustering.ipynb`, o rascunho das duas páginas está em `report/Group21_Bonus_FuzzyClustering.md` e as figuras em `report/figures/`.

- **Implementação.** O fuzzy c-means foi escrito em NumPy, porque o scikit-learn, a biblioteca que usamos como nas aulas, não o tem. Trabalha no espaço da fusão e é ajustado nos 12.227 membros de referência. Antes de qualquer resultado novo, o notebook reproduz o R² de 0,652 dos segmentos finais e o ARI de 0,827 do K-means direto.
- **Número de grupos.** Os índices de validade não escolhem nenhum: o coeficiente de partição normalizado fica entre 0,26 e 0,34 para c de 2 a 8 e prefere c = 2, o Xie–Beni prefere c = 5 (valores depois da correção da convergência, secção 16) e a entropia cresce com c nesta grelha.
- **Duro contra suave.** A melhor solução suave encontrada é a mesma a partir de dez sementes aleatórias ou dos centros dos seis segmentos (objetivo 3.393,0); não está provado que seja o ótimo global. Mantém quatro segmentos, com 88% a 99% dos membros. Divide os Core desk users pela antiguidade e pelo gasto e deixa os Guest hosts sem centro: na geometria de partida, os passes de convidados são 70% da distância ao quadrado entre o centro dos Guest hosts e o dos high spenders. O ARI com os segmentos finais é 0,684, contra 0,827 do K-means.
- **Pertenças.** Com os centros fixos nos seis segmentos, 68,8% dos membros têm maioria (pelo menos 0,5) no seu segmento: 96% nos Dormant long-standing, 89% nos Short-stay light users, 61% nos Core desk users, 56% nos Event organisers, 46% nos Established high spenders e 23% nos Guest hosts. Há 31,2% de membros disputados. As maiores fronteiras são Core–Short-stay (1.313, membros novos), Core–Established (1.042) e Established–Guest hosts (652).
- **Ações.** Dos 2.917 elegíveis abertos, 73,7% têm maioria no segmento. O público mais incerto é o do pacote de anfitriões: só 11 dos 218 elegíveis (5,0%) têm maioria. A proposta inicial, oferecer o pacote a todos os 521 que emitem passes, foi substituída por um piloto com grupo de controlo (secção 16).

**O que corrigimos durante o trabalho**

- **Os nomes dos grupos suaves.** A primeira versão nomeava-os pela correspondência com os segmentos, e o grupo chamado "Guest hosts" era, afinal, metade dos Core desk users. Passámos a nomeá-los pelo centro de onde partiram e a medir as pertenças nos centros dos segmentos.
- **Os limiares.** Os limiares fixos de 0,7 e 0,5 dependiam muito de m: com m = 2,5, quase nenhum membro ficava firme. Passámos aos níveis "maioria", "pluralidade" e "mais perto de outro segmento", e mostramos as quotas para m = 1,5, 2 e 2,5. A ordem dos segmentos quase não muda.
- **Um falso risco de saída.** Os 335 Established high spenders que se inclinam para os Dormant pareciam estar em risco: pagam a mediana mais alta (683 €/mês) e a utilização é 0,11. Mas 307 são escritórios privados, e a secção 5 do notebook principal mostra que estes membros vêm pouco mas não se afastam. A recomendação passou a ser registar à parte as renovações dos 162 abertos, em vez de os tratar como risco.
- **Duas populações diferentes.** Os 2.773 membros fora da referência não são os 2.765 com receita imputada, por isso a comparação usa a flag de imputação.
- **O limite de duas páginas.** O primeiro rascunho tinha cerca de 950 palavras, duas figuras e uma tabela. Estimámos cerca de 3,4 páginas num A4 com a formatação base do Word (Calibri 11, margens de 2,54 cm). Encurtámo-lo para cerca de 470 palavras e mantivemos as duas figuras e a tabela, o que dá cerca de 1,9 páginas na mesma formatação.
- **Figuras legíveis no relatório.** As duas figuras do rascunho tinham 10 a 11 polegadas de largura e, à largura da página, o texto ficava com cerca de 6 pt. Passaram a ter 7,5 polegadas, e o texto fica com cerca de 8 pt. Os números não mudaram.

**Dendrograma multi-perspetiva.** A app está em `dendrogram_app/` e os testes em `tests/test_dendrogram.py`.

- **As árvores.** É uma app Streamlit + Plotly no estilo do dashboard da Entrega 1, com as quatro árvores do notebook (a secção 16 acrescenta duas exploratórias):
  - valor, com 16 folhas: quatro subgrupos K-means de cada segmento, fundidos por Ward ponderado;
  - comportamento, com 24 folhas construídas da mesma forma;
  - serviços: os 32 padrões, com ligação média e distância de Jaccard, como na secção 15 do notebook;
  - segmentos finais: as 23 combinações, com Ward ponderado, como na secção 16.
- **Fidelidade ao notebook.** O corte em seis das árvores dos serviços e dos segmentos finais reproduz exatamente os seis perfis e os seis segmentos. Nas árvores de valor e de comportamento, o corte no k do notebook concorda com os segmentos K-means a ARI 0,922 e 0,878 (0,638 e 0,721 antes da correção dos pesos da secção 16); o notebook encontrou 0,778 e 0,583 entre K-means e Ward nos membros.
- **Funcionalidades.**
  - Navegação: clicar num nó abre-o (um callback abre-o antes de a página ser redesenhada). Há botões para o pai e para as duas partes, um seletor dos grupos do corte e um painel de detalhe com o perfil do grupo ao lado das duas partes.
  - Comparação: com outra perspetiva ou com o plano, o tipo de conta, a idade, o país e o setor, em barras e num mapa de calor com o ARI.

  Como no notebook (secção 8), a demografia não entra nas árvores do notebook; a árvore demográfica da secção 16 é exploratória e não mexe nos segmentos.
- **A granularidade.** O corte depende do número de subgrupos: com 4, 6, 8 e 12 subgrupos por segmento, o ARI no corte do notebook é 0,922, 0,589, 0,723 e 0,576 no valor e 0,878, 0,802, 0,659 e 0,616 no comportamento (valores depois da correção da secção 16; antes, 0,64, 0,32, 0,41 e 0,45 no valor). Ficaram quatro subgrupos, para a árvore ser legível, e a app mostra a concordância e esta sensibilidade.
- **O vídeo.** O vídeo de até cinco minutos fica a cargo do grupo; o guião está em `dendrogram_app/README.md`.

**Verificação**

- **Notebook do fuzzy.** Tem 21 células (8 de código, 274 linhas não vazias) e corria em cerca de 22 segundos, a partir da raiz e de `notebooks/`, com outputs idênticos (os números depois da revisão estão na secção 16). Uma verificação automática confirmou que cada número do texto do notebook e do rascunho aparece nos outputs; só os números de aluno ficam de fora.
- **Testes.** `python -m pytest tests -q` passou os 6 testes: 3 do dashboard da Entrega 1 e 3 do dendrograma (11 depois da secção 16).
- **App.** O servidor arrancou e respondeu. Não há exportação estática do Plotly neste ambiente, por isso verificámos as figuras das árvores reproduzindo a geometria das traces em Matplotlib.

**Anexos.** `report/Group21_Clustering_Annexes.md` tem:

- a Contribution Statement, com João Frade preenchido, e Alfredo Soudo e Maria Coutinho por preencher;
- a Responsibility Statement;
- o AI Usage Statement, em branco: o grupo decide o que escrever.

## 16. Revisão independente dos componentes de bónus (16 de dezembro)

O Codex reviu, numa cópia, os 12 ficheiros por publicar sobre o commit 20af8d6. Reexecutou os dois notebooks e os testes, abriu a app num navegador e refez os cálculos com scripts próprios. O veredicto foi:

- não publicar antes de corrigir os bónus;
- o notebook principal pode ficar como está;
- a Maria pode começar o relatório a partir do notebook principal em 20af8d6.

Nenhuma correção mexe nos 15.000 membros, nos seis segmentos, no ficheiro de segmentos ou nos resultados do notebook principal. Verificámos cada ponto antes de o aplicar.

**O que estava errado e foi corrigido**

- **Os pesos das árvores de valor e de comportamento (erro nosso).** Ao calcular a primeira folha, os membros dos segmentos ainda por visitar tinham folha 0 e entravam no centro e no peso dessa folha. A folha 0 pesava 10.511 em vez de 834 no valor e 10.610 em vez de 202 no comportamento. Como as atribuições finais estavam certas, contar os membros não detetava o erro. Um teste novo, que falhou antes da correção, compara agora os pesos e os centros com os membros de cada folha. O ARI no corte do notebook passou de 0,638 para 0,922 no valor e de 0,721 para 0,878 no comportamento. As leituras das árvores mudaram:
  - no valor, os dois segmentos de gasto alto formam subárvores completas;
  - no comportamento, só os Event organisers e a Long absence formam subárvores completas, e os Meeting-room users partilham uma com 202 Regular desk users;
  - a Long absence junta-se na fusão 19 de 23 (altura 73,4), e não cedo.
- **A convergência do fuzzy.** As corridas paravam sem aviso às 300 iterações. Em c = 5, os dez arranques atingiam o limite (convergem entre 856 e 1.557 iterações). Agora o limite é de 2.000 iterações e a corrida para com um erro se não convergir. Em c = 5, o Xie–Beni passou de 0,395 para 0,329, claramente abaixo do valor em c = 2 (0,398), e o coeficiente modificado passou de 0,312 para 0,319. Os resultados com seis grupos, a B1 e a B2 não mudaram. O notebook passou a correr em cerca de 37 segundos.
- **A legenda da B2.** O eixo dizia "segunda maior pertença". Para 888 dos 4.680 membros disputados, o segmento mais próximo já não é o seu, e a coluna mostra a maior pertença de todas. O eixo passou a "maior pertença entre os outros cinco segmentos" e a figura foi reexportada. As contagens não mudaram.
- **A oferta do pacote de anfitriões.** "Oferecer a todos os 521" era forte demais. Os 521 vêm da intensidade depois da preparação, que inclui 38 valores imputados. O notebook passou a mostrar três definições ao longo da ordem de contacto do notebook principal:
  - intensidade positiva depois da preparação: 521 membros;
  - passes emitidos registados: 483;
  - flag de uso: 590.

  Dos 483 com passes registados, 36 vão primeiro para a verificação de faturação e 215 para o onboarding. Ficam 232 livres para uma oferta: 112 Guest hosts e 120 de outros segmentos. Só 24 deles não eram já abrangidos por alguma regra. A recomendação passou a ser um piloto com grupo de controlo nesses 232. A regra base dos 218 Guest hosts elegíveis mantém-se: 101 recebem primeiro o onboarding e 117 recebem primeiro a oferta. O número deles com maioria depende de m: 115, 11 e 3 para m = 1,5, 2 e 2,5.
- **O estado da app.** Ao mudar de perspetiva e voltar, o corte e a comparação voltavam ao início, porque o Streamlit apaga as chaves dos widgets que não desenha. O seletor de grupos também ficava com a escolha antiga depois de navegar. Corrigimos isto guardando cópias das chaves na sessão e limpando o seletor depois de navegar. Dois testes novos reproduziam os dois problemas antes da correção.

**O que acrescentámos**

- **Duas árvores exploratórias.** O João decidiu acrescentá-las para cobrir as perspetivas temporal e demográfica do critério:
  - a demográfica junta as 54 combinações de faixa etária e país, com indicadores binários e Ward ponderado, e mantém visível a idade desconhecida. O primeiro corte dá quatro grupos (3.818, 3.592, 3.615 e 3.975), com ARI 0,007 face aos segmentos finais;
  - a temporal parte de 16 subgrupos K-means na antiguidade e no logaritmo dos dias sem visita, também com Ward ponderado. O primeiro corte dá quatro grupos (4.891, 3.909, 4.660 e 1.540), com ARI 0,527. O último grupo tem os 1.415 Dormant long-standing.

  Não há partição do notebook com que as comparar. Por isso, o primeiro corte é o maior salto de altura entre três e seis grupos, e a app identifica-as como exploratórias. Não entram na fusão.
- **A sensibilidade à granularidade.** Com 4, 6, 8 e 12 subgrupos por segmento, o ARI é 0,922, 0,589, 0,723 e 0,576 no valor e 0,878, 0,802, 0,659 e 0,616 no comportamento. A app mostra estes valores.
- **O texto do fuzzy.** Acrescentámos as fontes e as fórmulas dos índices (Bezdek, 1981; Davé, 1996; Xie e Beni, 1991). A linguagem também ficou mais cuidadosa:
  - "melhor solução encontrada" em vez de ótimo;
  - centros fixos nas secções 4 a 6;
  - uma pertença de 0,8 não é uma probabilidade de 80%;
  - o público suave mede a proximidade ao perfil e não conta compradores;
  - "dois diagnósticos relacionados" em vez de "dois sinais independentes".

  Juntámos ainda dois números: os três maiores pares cobrem 3.007 dos 4.680 disputados, e os 307 escritórios privados que se inclinam para os Dormant foram comparados dentro do plano (0,77 visitas por semana, contra 5,16 nos outros 215).
- **O rascunho das duas páginas.** Recebeu as mesmas correções e foi encurtado para caber. A estimativa é de cerca de 1,87 páginas sem as referências, num A4 com a formatação base do Word. A paginação no template final está por confirmar.
- **Os READMEs.** Passaram a explicar a instalação primeiro, os testes que são saltados sem dados e os tempos novos. O guião do vídeo, com 4 min 35 s, usa os números verificados.

**O que não aplicámos e porquê**

- **Manter `report/` privado.** O João decidiu publicá-lo, para que as ligações do README e deste registo funcionem.
- **A exceção ASGI que o Codex viu ao servir um recurso estático.** Não se repetiu. A página, os recursos estáticos e duas cargas completas num navegador WebKit, uma delas com a mudança para a árvore temporal, responderam sem nenhum erro no registo do servidor.

**O que fica para o grupo**

- Gravar o vídeo, com até cinco minutos, depois de publicar, com a versão que estiver no GitHub e no navegador da gravação.
- Alfredo e Maria preenchem as suas contribuições. O grupo escreve o AI Usage, que ficou em branco por decisão do João, e os três confirmam a Responsibility depois de lerem a versão final.
- Confirmar se as duas páginas do bónus contam para as dez do corpo. Sem indicação da cadeira, a opção prudente é ficarem dentro das dez.

**Verificação (17 de dezembro)**

- **Testes.** `python -m pytest tests -q` passou os 11 testes, 3 do dashboard e 8 do dendrograma. Numa cópia sem dados, passam 2 testes do dendrograma e 6 são saltados.
- **Notebook do fuzzy.** Correu em cerca de 37 segundos a partir da raiz e de `notebooks/`, sem erros nem avisos. Os outputs são idênticos aos guardados. Cada número do texto do notebook e do rascunho aparece nos outputs, à exceção dos números de aluno e das páginas das referências.
- **App.** O servidor arrancou só em localhost e respondeu. As vistas foram verificadas em capturas.
- **Notebook principal e `delivery/`.** Não foram alterados.
