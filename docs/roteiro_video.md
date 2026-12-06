# Roteiro do vídeo (6 a 8 minutos)

**Antes de gravar:**
- Deixe abertos: o README no GitHub, o Colab já executado (ou o `streamlit run app.py`) e o VS Code com `poker_ia/ia.py`.
- Teste a chave do Gemini.
- Grave a tela com OBS, a gravação do Windows (Win+Alt+R) ou o Loom. Suba no YouTube como **não listado** ou no Google Drive com o link aberto.

---

## 1. Abertura e problema (0:00 – 1:00)

> "Olá, meu nome é ___ e vou apresentar o **Planning Poker IA**.
>
> O problema que escolhi é a **estimativa de histórias de usuário** em times ágeis. No Planning Poker, o time costuma sofrer com três coisas. Primeiro, **ancoragem**: o primeiro número dito puxa o resto do time. Segundo, **memória fraca**: ninguém lembra que uma história parecida custou 13 pontos há três sprints. Terceiro, **riscos escondidos**: integrações e requisitos vagos só aparecem no meio da sprint.
>
> Isso gera sprints com compromisso irreal, velocidade instável e retrabalho. Por isso o problema merece atenção."

## 2. A ferramenta (1:00 – 2:00)

*(mostrar o README, seção 2 e o diagrama)*

> "A ferramenta coloca um **jogador IA** na mesa do Planning Poker. O público-alvo são times Scrum durante o refinamento e o planejamento da sprint.
>
> As **entradas** são o histórico de histórias que o time já estimou, a nova história e os votos do time. As **saídas** são a carta da IA, a justificativa, os riscos, as dependências, perguntas para o Product Owner e, se a história for grande, uma sugestão de divisão.
>
> A diferença para simplesmente perguntar ao ChatGPT é que a IA **estima por analogia ao histórico do próprio time**, a resposta passa por **validação automática** e **a decisão é sempre do time**."

## 3. Conteúdos da disciplina (2:00 – 3:30)

*(mostrar o README, seção 3)*

> "Integrei cinco conteúdos da disciplina.
>
> **1. Métodos ágeis:** a ferramenta implementa as regras do Planning Poker. Se os votos estão a mais de uma carta de distância, quem votou a menor e a maior carta explica. A IA vota junto, com as cartas reveladas ao mesmo tempo, para não virar âncora.
>
> **2. Estimativas:** uso estimativa relativa **por analogia**. Primeiro, um algoritmo sem IA, o TF-IDF, encontra as histórias mais parecidas no histórico. Essas histórias vão no prompt como exemplos. Histórias de 13 ou mais pontos recebem sugestão de divisão por causa do cone da incerteza.
>
> **3. Engenharia de Requisitos:** a IA verifica se a história segue o INVEST, principalmente se é testável, e gera perguntas para o PO quando ela está vaga.
>
> **4. Métricas e qualidade:** o script `avaliar.py` mede acerto exato, acerto com margem de uma carta e erro médio, comparando a IA com um método sem IA.
>
> **5. Testes e DevOps:** são 18 testes automatizados. A IA é substituída por um dublê de teste, então os testes não dependem de internet, e o GitHub Actions roda tudo a cada push."

## 4. Demonstração (3:30 – 6:00)

*(no Colab ou no Streamlit)*

1. **Entradas:** mostre o histórico (22 histórias) e as novas histórias.
2. **N02, Pagamento com cartão.** Mostre as similares encontradas sem IA (H11 Pix aparece primeiro) e a estimativa base.
3. Mostre o **prompt** e diga: *"É aqui que a IA participa. Ela recebe as histórias de referência e devolve um JSON."*
4. Mostre a **resposta da IA**: carta, justificativa, riscos, dependências e perguntas.
5. **Rodada:** com os votos do time em 3 e 5, mostre o consenso ou o alerta de divergência da IA.
6. **N03, Melhorar o sistema.** *"A estimativa sem IA dá um número qualquer. A IA baixa a confiança e faz perguntas ao PO: a história não é testável."*
7. **N05, Recomendação de livros.** Mostre a sugestão de divisão (se a IA der 13 ou mais).
8. **Validação:** abra `poker_ia/ia.py`, função `validar_resposta`, e explique: *"se a IA citar uma história que não existe, a ferramenta detecta a alucinação e remove"*. Mostre o teste `test_historia_inventada_e_detectada` e rode `pytest`.
9. **Métricas:** mostre o resultado de `avaliar.py --ia`. Num teste real, a base acertou a carta exata em 23% (64% com margem de uma carta), e a IA acertou a exata em 68% (100% com margem de uma carta). Use os números da SUA execução, que podem variar um pouco.
10. **Decisão humana:** mostre o botão *Registrar no histórico*.

## 5. Análise crítica e encerramento (6:00 – 7:30)

> "**Benefícios:** a ferramenta traz o histórico do time para a discussão, antecipa riscos e dependências, detecta histórias vagas e explica o raciocínio.
>
> **Limitações:** a IA pode alucinar. Por isso valido a resposta, mas a validação não pega um risco inventado, por exemplo. Ela não conhece a arquitetura nem a experiência real do time. Se o histórico tiver viés, ela repete esse viés. A mesma história pode receber cartas diferentes em execuções diferentes. E os dados vão para uma API externa, o que é um cuidado de privacidade.
>
> Por isso a **validação humana é essencial**: a IA nunca grava uma estimativa, só o time decide.
>
> **Melhorias futuras:** ler o backlog do Jira ou GitHub, usar o tempo real gasto para calibrar e permitir votação multiusuário em tempo real.
>
> O código, as instruções e o notebook estão no link do GitHub. Obrigado!"

---

**Dica:** depois de rodar `avaliar.py --ia`, anote os números reais da IA e fale-os no vídeo. Se a IA não for melhor que a base em alguma métrica, **diga isso**: análise crítica honesta vale ponto.
