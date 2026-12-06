# 🃏 Planning Poker IA

[![Testes](https://github.com/Ddavidi/planning-poker-ia/actions/workflows/testes.yml/badge.svg)](https://github.com/Ddavidi/planning-poker-ia/actions/workflows/testes.yml)
[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Ddavidi/planning-poker-ia/blob/main/demo.ipynb)

> Trabalho Prático Integrador: Fundamentos de Engenharia de Software (PUC Minas): *Engenheiro de Software com IA*.

Um **"jogador IA"** que participa da sessão de **Planning Poker** de um time Scrum. Ele estima a história **por analogia** às histórias que o próprio time já estimou, explica o raciocínio e aponta riscos, dependências, dúvidas para o Product Owner e sugestões de divisão. **A IA não decide: ela é só mais um voto.** A estimativa final é sempre do time.

---

## 1. Problema

Estimar histórias de usuário é uma das atividades mais difíceis do desenvolvimento ágil:

- **Ancoragem:** o primeiro número falado (geralmente do dev mais sênior) puxa o resto do time.
- **Memória fraca do histórico:** o time não lembra que uma história parecida custou 13 pontos três sprints atrás.
- **Riscos escondidos:** integrações, dependências e requisitos vagos só aparecem no meio da sprint.
- **Histórias vagas** ("quero que o sistema fique melhor") recebem um número mesmo assim.

Quem sofre com isso: times Scrum/Kanban, Scrum Masters e Product Owners. O resultado são sprints com compromisso irreal, velocidade instável e retrabalho.

## 2. A ferramenta

| | |
|---|---|
| **Objetivo** | Apoiar a estimativa em story points com uma opinião independente, fundamentada no histórico do time. |
| **Público-alvo** | Times ágeis durante o *Sprint Planning* / *Backlog Refinement*. |
| **Entradas** | Histórico de histórias já estimadas (`dados/historico.csv`), a nova história e os votos do time. |
| **Saídas** | Carta da IA, confiança, justificativa, histórias de referência, riscos, dependências, perguntas ao PO, sugestão de divisão, alertas de divergência e de validação. |

### Funcionalidades (✅ implementado · 🔜 planejado)

- ✅ Busca das histórias mais parecidas no histórico (TF-IDF + cosseno, **sem IA**)
- ✅ Estimativa base sem IA (média ponderada das similares), para comparação
- ✅ Estimativa pela IA (LLM) com justificativa, riscos, dependências, perguntas ao PO e divisão de histórias grandes
- ✅ **Validação automática da resposta da IA:** carta fora da escala, JSON inválido (nova tentativa) e **histórias de referência inventadas (alucinação)**
- ✅ Regras do Planning Poker: consenso, quem deve explicar o voto, alerta quando a IA diverge do time
- ✅ Decisão final humana, registrada no histórico (realimenta as próximas estimativas)
- ✅ Avaliação de acurácia (*leave-one-out*) da estimativa base e da IA
- ✅ Testes automatizados + integração contínua (GitHub Actions)
- 🔜 Integração com Jira/GitHub Issues para ler o backlog
- 🔜 Usar o tempo real gasto (não só os pontos) para calibrar estimativas
- 🔜 Sessão multiusuário em tempo real (cada membro vota do seu computador)

### Como funciona

```
 nova história ──► [similaridade.py] ──► histórias parecidas ──► estimativa BASE (sem IA)
                         │
                         ▼
                   [ia.py] monta prompt com as histórias parecidas como exemplos
                         │
                         ▼
                   LLM (Gemini) ──► JSON ──► [ia.py] VALIDAÇÃO (escala, campos, alucinação)
                         │
                         ▼
 votos do time ──► [votacao.py] regras do Planning Poker + alerta de divergência da IA
                         │
                         ▼
                   DECISÃO DO TIME ──► [historico.py] grava no histórico
```

| Arquivo | Responsabilidade |
|---|---|
| `poker_ia/escala.py` | Escala Fibonacci (1, 2, 3, 5, 8, 13, 21) e utilitários |
| `poker_ia/historico.py` | Leitura do histórico e registro da decisão final |
| `poker_ia/similaridade.py` | TF-IDF, similaridade e estimativa base (sem IA) |
| `poker_ia/ia.py` | Prompt, clientes de LLM, validação da resposta, novas tentativas |
| `poker_ia/votacao.py` | Regras da rodada de Planning Poker |
| `app.py` | Interface web (Streamlit) |
| `demo.ipynb` | Demonstração passo a passo (Google Colab) |
| `avaliar.py` | Métricas de acurácia |
| `tests/` | Testes automatizados (a IA é substituída por um dublê) |

## 3. Conteúdos da disciplina aplicados

1. **Métodos ágeis (Scrum / Planning Poker).** A ferramenta implementa as regras do Planning Poker: votos simultâneos, escala Fibonacci e discussão quando os votos divergem (quem votou a menor e a maior carta explica). A IA entra como um participante que vota **depois** de o time fechar suas cartas, para não gerar ancoragem. A decisão continua com o time, respeitando a auto-organização.
2. **Estimativas de software.** Usa **estimativa relativa por analogia**: a nova história é comparada com histórias já estimadas pelo próprio time, e essas referências vão no prompt. Histórias de 13+ pontos recebem sugestão de divisão, porque estimativas grandes têm incerteza maior (cone da incerteza).
3. **Engenharia de Requisitos.** A IA avalia se a história é clara e testável (critérios **INVEST**) e gera **perguntas para o PO** quando ela está vaga. Exemplo: a história `N03 - Melhorar o sistema` deve receber confiança baixa e pedidos de esclarecimento, enquanto o método sem IA simplesmente devolve um número.
4. **Métricas e qualidade de software.** O `avaliar.py` mede a qualidade das estimativas com acerto exato, acerto ±1 carta e erro médio em cartas, comparando a IA com o método base. Isso permite avaliar a solução com dados em vez de impressão.
5. **Testes e DevOps.** 19 testes automatizados com `pytest`. O modelo de IA é substituído por um **dublê de teste** (`ClienteFalso`), então os testes são determinísticos e rodam sem internet. O GitHub Actions executa os testes a cada *push* (integração contínua).

## 4. Como testar

### Opção A: Google Colab (mais fácil)

1. Pegue uma chave gratuita do Gemini em <https://aistudio.google.com/apikey>.
2. Clique em **[Abrir no Colab](https://colab.research.google.com/github/Ddavidi/planning-poker-ia/blob/main/demo.ipynb)**.
3. Menu `Ambiente de execução > Executar tudo` e cole a chave quando for pedida.

### Opção B: interface web local

```bash
git clone https://github.com/Ddavidi/planning-poker-ia.git
cd planning-poker-ia
pip install -r requirements.txt
streamlit run app.py
```

Cole a chave do Gemini na barra lateral, escolha uma história de exemplo, ajuste os votos do time e clique em **Revelar cartas**.

Sem chave, a ferramenta continua funcionando no modo **somente estimativa base** e avisa que a IA está indisponível.

> Outros provedores: defina `OPENAI_API_KEY` (e, se for o caso, `OPENAI_BASE_URL` e `OPENAI_MODEL`) para usar qualquer API compatível com OpenAI, como OpenAI ou Groq. Para trocar o modelo do Gemini, use `GEMINI_MODEL`.

### Testes e métricas

```bash
pytest -v                # testes automatizados (não precisam de chave)
python avaliar.py        # acurácia da estimativa base
python avaliar.py --ia   # acurácia da IA (precisa de GEMINI_API_KEY)
```

Resultado obtido com `gemini-3.5-flash-lite` nas 22 histórias do histórico (validação *leave-one-out*):

```
Base  n=22 | exato 23% | ±1 carta  64% | erro médio 1.41 cartas
IA    n=22 | exato 68% | ±1 carta 100% | erro médio 0.32 cartas
```

A estimativa base só compara palavras. Por isso erra muito em histórias com texto parecido e complexidade diferente, como "Pagamento via Pix" (13 pontos, base estimou 3). A IA considera integrações, regras de negócio e infraestrutura e acertou esse caso.

O erro mais relevante da IA foi "Integração com sistema acadêmico": 21 pontos reais, e ela estimou 13. A IA tende a não chegar ao topo da escala, o que mostra que o time deve continuar decidindo. Como o modelo não é determinístico, os números podem variar um pouco entre execuções.

## 5. Análise crítica

**Benefícios**
- Traz para a mesa o **histórico do time**, que normalmente é esquecido.
- Revela riscos e dependências **antes** da sprint começar.
- Detecta histórias vagas e gera perguntas concretas para o PO.
- Explica o raciocínio, o que alimenta a discussão (não é uma "caixa-preta" que só dá um número).

**Limitações e riscos**
- **Alucinação:** a IA pode citar histórias que não existem ou inventar riscos. Mitigação: a validação compara os IDs citados com o histórico e remove os inventados, mostrando um alerta.
- **Respostas fora do formato:** mitigação com JSON obrigatório, validação e nova tentativa automática.
- **Viés do histórico:** se o time sempre subestimou, a IA aprende a subestimar. Histórico pequeno gera estimativas fracas.
- **Contexto limitado:** a IA não conhece a arquitetura, a dívida técnica nem a experiência real do time.
- **Não determinismo:** a mesma história pode receber cartas diferentes (a temperatura baixa, 0.2, reduz isso).
- **Ancoragem invertida:** se o time olhar a carta da IA antes de votar, a IA vira a âncora. Por isso as cartas são reveladas juntas.
- **Privacidade:** as histórias são enviadas a uma API externa; em empresas, use um modelo aprovado pela organização.

**Validação humana:** a IA nunca grava uma estimativa. Só a decisão do time é registrada, e os alertas existem justamente para provocar discussão, não para substituí-la.

## 6. Dados

Os dados em `dados/` são **fictícios**: um sistema de biblioteca universitária, com 22 histórias estimadas e 5 novas histórias de exemplo (incluindo uma propositalmente vaga e uma grande).
