# Roteiro do vídeo (6 a 8 minutos)

## Antes de gravar (faça nesta ordem)

1. Abra o notebook pelo botão **"Open in Colab"** do README e rode **Ambiente de execução → Executar tudo**.
2. **Espere terminar tudo ANTES de gravar.** A parte 8 (avaliação) leva 3 a 4 minutos. No vídeo você só vai **rolar a tela e mostrar as saídas prontas**, sem esperar ao vivo.
3. Anote os números da parte 8 da SUA execução (linhas `Base` e `IA`).
4. Deixe abertas 3 abas:
   - **A:** o README no GitHub
   - **B:** o Colab já executado
   - **C:** no GitHub, o arquivo `poker_ia/ia.py`, rolado até a função `validar_resposta`
5. Grave com o **Loom** (já gera o link), o OBS ou Win+Alt+R.

> Os números abaixo são os da **sua execução de 06/12** (o PDF do Colab). Se você rodar de novo, a IA pode mudar um pouco; nesse caso, fale o que estiver na tela.

---

## 1. Abertura e problema (0:00 – 1:00) · aba A

> "Olá, meu nome é ___ e vou apresentar o **Planning Poker IA**, uma ferramenta que usa inteligência artificial para apoiar a **estimativa de histórias de usuário** em times ágeis.
>
> No Planning Poker, os times costumam enfrentar três problemas. Primeiro, a **ancoragem**: o primeiro número falado, geralmente do desenvolvedor mais experiente, puxa o voto dos outros. Segundo, a **memória fraca**: ninguém lembra que uma história parecida custou 13 pontos três sprints atrás. Terceiro, os **riscos escondidos**: integrações, dependências e requisitos vagos só aparecem no meio da sprint.
>
> O resultado são sprints com compromisso irreal, velocidade instável e retrabalho. Por isso esse problema é relevante para a Engenharia de Software."

## 2. A ferramenta (1:00 – 2:00) · aba A, seção 2 e diagrama

> "A ideia é colocar um **jogador IA** na mesa do Planning Poker. O público-alvo são times Scrum, durante o refinamento do backlog e o planejamento da sprint.
>
> As **entradas** são três: o histórico de histórias que o time já estimou, a nova história e os votos do time. As **saídas** são a carta da IA, o nível de confiança, a justificativa, os riscos, as dependências, perguntas para o Product Owner e, quando a história é grande, uma sugestão de divisão.
>
> *(apontar o diagrama)* O fluxo funciona assim: primeiro, um algoritmo **sem IA** busca as histórias mais parecidas no histórico. Essas histórias vão no prompt como exemplos. A IA devolve uma resposta em JSON, que a ferramenta **valida automaticamente**. Por fim, a carta da IA é comparada com os votos do time, e **a decisão final é sempre do time**.
>
> A diferença para simplesmente perguntar ao ChatGPT é essa: a IA estima **com base no histórico do próprio time**, a resposta é **verificada**, e ela é só **mais um voto**."

## 3. Conteúdos da disciplina (2:00 – 3:30) · aba A, seção 3

> "A solução integra cinco conteúdos da disciplina.
>
> **Primeiro, métodos ágeis.** A ferramenta implementa as regras do Planning Poker: escala de Fibonacci e, quando os votos ficam a mais de uma carta de distância, quem votou a menor e a maior carta explica o voto. A IA revela a carta junto com o time, para não virar âncora.
>
> **Segundo, estimativas.** Uso **estimativa relativa por analogia**. As histórias parecidas, encontradas pelo algoritmo TF-IDF, viram exemplos no prompt. Histórias de 13 pontos ou mais recebem sugestão de divisão, porque estimativas grandes têm muita incerteza.
>
> **Terceiro, engenharia de requisitos.** A IA avalia se a história segue os critérios **INVEST**, principalmente se é clara e testável. Quando está vaga, ela gera perguntas para o Product Owner.
>
> **Quarto, métricas e qualidade.** Criei um script de avaliação que mede a acurácia das estimativas: acerto exato, acerto com margem de uma carta e erro médio. Ele compara a IA com o método sem IA, então a qualidade é medida com dados.
>
> **Quinto, testes e DevOps.** São 19 testes automatizados. A IA é substituída por um **dublê de teste**, então os testes não dependem de internet. O GitHub Actions roda todos os testes a cada envio de código, e esse selo verde no README mostra que eles estão passando."

## 4. Demonstração (3:30 – 6:00) · aba B (Colab)

**Partes 2 e 3, entradas e parte sem IA.** Role até a tabela do histórico.
> "Estas são as entradas: 22 histórias já estimadas de um sistema de biblioteca fictício, e 5 histórias novas. Vou estimar a N02, 'Pagamento de multa com cartão'. Primeiro, sem IA, a ferramenta encontra as histórias parecidas. A mais próxima é a H11, pagamento via Pix, com 13 pontos. A estimativa base, sem IA, deu **8 pontos**."

**Parte 4, o prompt.**
> "**É aqui que a IA participa.** Este é o prompt enviado ao Gemini: as regras, o formato JSON obrigatório, as histórias de referência e a nova história."

**Parte 4, a resposta.**
> "A IA estimou **13 pontos**, com confiança **alta**. Na justificativa, ela comparou com a H11 do Pix, porque as duas exigem integração com gateway de pagamento, e usou como referência a H11 e a H10. Ela apontou riscos, como a **integração com o gateway** e o **tratamento de cartões recusados**. Listou dependências, como ter o **gateway configurado** e o **cálculo de multa (H10) pronto**. Fez perguntas ao PO, por exemplo: *o sistema deve guardar os dados do cartão?* E, como deu 13, sugeriu **dividir em duas histórias**: uma para o pagamento e outra para a baixa automática."

**Parte 5, a rodada.**
> "Agora o time vota: dois votos 3 e dois votos 5. Como os votos estão a uma carta de distância, há consenso. Mas a IA votou **13**, bem acima da mediana do time, que é **5**, e a ferramenta gerou um **alerta**: o time deve ler os riscos antes de decidir. A IA não decide, ela provoca a discussão."

**Parte 6, a história vaga.**
> "Este é um caso importante: 'Melhorar o sistema'. É uma história ruim, porque não é testável. A estimativa sem IA deu **5 pontos**, como se fosse uma história normal. A IA deu **21 pontos**, o máximo da escala, com confiança **baixa**. Ela explicou que a história é vaga demais e fez perguntas ao PO, como *quais telas estão lentas* e *quais métricas de desempenho devemos atingir*. Ainda sugeriu **dividir em três histórias concretas**, como *a listagem de livros carregar em menos de 2 segundos*."

**Parte 7, recomendação de livros.**
> "Aqui a IA deu **8 pontos**, com confiança **média**. Ela posicionou a história entre o relatório de livros mais emprestados, H14, de 5 pontos, e o dashboard, H15, de 13 pontos, e explicou o porquê. Como ficou abaixo de 13, ela **não precisou sugerir divisão**, o que está correto pela regra."

**Aba C, validação.** Mostre a função `validar_resposta`.
> "Como a IA pode errar, a resposta passa por validação. Se a IA der uma carta fora da escala, ela é ajustada. Se o JSON vier quebrado, a ferramenta pede de novo. E se a IA citar uma história que **não existe** no histórico, a ferramenta detecta a **alucinação**, remove a referência e mostra um alerta."

**Parte 8, métricas.** Role até o final.
> "Para avaliar a qualidade, estimei cada uma das 22 histórias do histórico como se fosse nova e comparei com o valor real do time. O método sem IA acertou a carta exata em **23%** das histórias, e ficou a no máximo uma carta do valor real em **64%**. A IA acertou a carta exata em **57%**, e ficou a no máximo uma carta em **100%** dos casos. O erro médio caiu de **1,41 cartas** para **0,43 carta**.
>
> Em uma história, a H19, a IA não respondeu: o Google retornou o erro **503, modelo sobrecarregado**. Por isso a IA foi avaliada em 21 histórias. Para a comparação ser justa, a linha Base* mostra o método sem IA nessas mesmas 21: **24%** de acerto exato."

**Parte 9, decisão humana.**
> "Por fim, quem registra a estimativa é o time. Essa função grava a decisão no histórico, e a história passa a servir de referência para as próximas estimativas."

## 5. Análise crítica e encerramento (6:00 – 7:30) · aba A, seção 5

> "**Benefícios:** a ferramenta traz o histórico do time para a discussão, antecipa riscos e dependências, identifica histórias vagas e explica o próprio raciocínio.
>
> **Limitações e riscos:**
> - A IA pode alucinar. A validação pega histórias inventadas, mas não pega, por exemplo, um risco inventado.
> - Ela não conhece a arquitetura, a dívida técnica nem a experiência real do time.
> - Se o histórico tiver viés, por exemplo um time que sempre subestima, a IA repete esse viés.
> - Ela tende a evitar os extremos. Na avaliação, a integração com o sistema acadêmico, H18, tinha **21 pontos** e a IA estimou **13**.
> - A mesma história pode receber cartas diferentes em execuções diferentes.
> - A ferramenta depende de uma **API externa**. No plano gratuito há limite de chamadas por minuto, e durante os testes recebi erros **429**, de limite excedido. Por isso implementei espera automática e nova tentativa. Na demonstração também apareceu um erro **503**, de serviço sobrecarregado, em uma das histórias.
> - As histórias são enviadas a um serviço externo, então numa empresa é preciso cuidar da privacidade.
>
> Por tudo isso, **a validação humana é essencial**: a IA nunca grava uma estimativa, só o time decide.
>
> **Melhorias futuras, ainda não implementadas:** ler o backlog direto do Jira ou do GitHub, usar o tempo real gasto em cada história para calibrar as estimativas e permitir votação em tempo real, com cada membro no seu computador.
>
> O código, as instruções e o notebook estão no repositório do GitHub. Obrigado!"

---

## Checklist final

- [ ] O vídeo ficou entre **6 e 8 minutos**
- [ ] Mostrei **onde a IA participa** (o prompt e a resposta)
- [ ] Citei os **3 ou mais conteúdos** e expliquei como cada um entra na solução
- [ ] Falei das **limitações** e da **validação humana**
- [ ] Deixei claro o que é **melhoria futura** (não implementada)
- [ ] Abri o link do vídeo e o do GitHub numa **aba anônima** e os dois estão acessíveis
- [ ] Enviei os dois links no Canvas
