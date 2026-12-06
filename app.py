"""Interface web do Planning Poker IA.

Execute com:  streamlit run app.py
"""

import os
from pathlib import Path

import streamlit as st

from poker_ia import (
    ESCALA,
    Historia,
    RespostaInvalida,
    analisar_rodada,
    buscar_similares,
    carregar_historias,
    criar_cliente,
    estimar_com_ia,
    estimativa_base,
    registrar_decisao,
)

PASTA = Path(__file__).parent / "dados"
HISTORICO = PASTA / "historico.csv"

st.set_page_config(page_title="Planning Poker IA", page_icon="🃏", layout="wide")
st.title("🃏 Planning Poker IA")
st.caption("Um 'jogador IA' que estima histórias por analogia ao histórico do time. Quem decide é o time.")

# ------------------------------------------------------------------ barra lateral: configuração
with st.sidebar:
    st.header("Configuração")
    chave = st.text_input("Chave da API Gemini", type="password", value=os.getenv("GEMINI_API_KEY", ""),
                          help="Gratuita em aistudio.google.com/apikey")
    if chave:
        os.environ["GEMINI_API_KEY"] = chave
    modelo = st.text_input("Modelo", value=os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite")
    os.environ["GEMINI_MODEL"] = modelo
    k = st.slider("Histórias de referência no prompt", 1, 6, 4)
    st.divider()
    st.markdown("**Escala:** " + " · ".join(map(str, ESCALA)))

historico = carregar_historias(HISTORICO)
novas = carregar_historias(PASTA / "novas_historias.csv")

with st.expander(f"📚 Histórico do time ({len(historico)} histórias já estimadas)"):
    st.dataframe([vars(h) for h in historico], hide_index=True, width="stretch")

# ------------------------------------------------------------------ 1. história
st.subheader("1. História a estimar")
opcoes = {f"{h.id} — {h.titulo}": h for h in novas}
escolha = st.selectbox("Escolha um exemplo ou escreva a sua", ["✏️ Escrever nova história"] + list(opcoes))
modelo_hist = opcoes.get(escolha, Historia("N99", "", ""))
c1, c2 = st.columns([1, 3])
titulo = c1.text_input("Título", value=modelo_hist.titulo)
descricao = c2.text_area("Descrição (formato: Como..., quero..., para...)", value=modelo_hist.descricao, height=80)
historia = Historia(modelo_hist.id, titulo, descricao)

# ------------------------------------------------------------------ 2. votos do time
st.subheader("2. Votos do time (cartas fechadas)")
nomes = ["Ana (dev)", "Bruno (dev)", "Carla (QA)", "Diego (dev)"]
cols = st.columns(len(nomes))
votos = {n: c.select_slider(n, options=ESCALA, value=3, key=n) for n, c in zip(nomes, cols)}

# ------------------------------------------------------------------ 3. revelar
if st.button("🃏 Revelar cartas (time + IA)", type="primary", disabled=not (titulo and descricao)):
    similares = buscar_similares(historia, historico, k=k)
    st.session_state.resultado = {"similares": similares, "base": estimativa_base(similares), "votos": votos}
    try:
        with st.spinner("A IA está analisando a história..."):
            est, _ = estimar_com_ia(historia, historico, criar_cliente(), k=k)
        st.session_state.resultado["ia"] = est
    except (ValueError, RuntimeError, RespostaInvalida) as erro:
        st.session_state.resultado["ia"] = None
        st.session_state.resultado["erro"] = str(erro)

res = st.session_state.get("resultado")
if res:
    est = res.get("ia")
    st.subheader("3. Cartas reveladas")
    cartas = st.columns(len(res["votos"]) + 2)
    for col, (nome, v) in zip(cartas, res["votos"].items()):
        col.metric(nome, v)
    cartas[-2].metric("🤖 IA", est.pontos if est else "—")
    cartas[-1].metric("📐 Base (sem IA)", res["base"] or "—", help="Média ponderada das histórias mais parecidas")

    if res.get("erro"):
        st.warning(f"IA indisponível: {res['erro']}  \nMostrando apenas a estimativa base.")

    rodada = analisar_rodada(res["votos"], est.pontos if est else None)
    if rodada.consenso and not rodada.alertas:
        st.success(f"✅ Consenso! Mediana do time: {rodada.mediana} pontos.")
    for alerta in rodada.alertas:
        st.warning(alerta)

    if est:
        st.subheader("4. Raciocínio da IA")
        a, b = st.columns(2)
        a.markdown(f"**Confiança:** {est.confianca}")
        a.info(est.justificativa)
        a.markdown("**Histórias usadas como referência:** " + (", ".join(est.historias_referencia) or "nenhuma"))
        for titulo_lista, itens in [
            ("⚠️ Riscos", est.riscos),
            ("🔗 Dependências", est.dependencias),
            ("❓ Perguntas para o PO", est.perguntas_para_o_po),
            ("✂️ Sugestão de divisão", est.sugestao_divisao),
        ]:
            if itens:
                b.markdown(f"**{titulo_lista}**\n" + "\n".join(f"- {i}" for i in itens))
        for alerta in est.alertas:
            st.error("Validação: " + alerta)
        with st.expander("Ver prompt enviado à IA"):
            st.code(est.prompt, language="text")

    with st.expander("🔎 Histórias similares encontradas (sem IA)"):
        st.dataframe(
            [{"id": h.id, "título": h.titulo, "pontos": h.pontos, "similaridade": s} for h, s in res["similares"]],
            hide_index=True,
        )

    # -------------------------------------------------------------- 5. decisão humana
    st.subheader("5. Decisão final do time")
    st.caption("A IA é só mais um voto. A estimativa registrada é a que o time decidir.")
    final = st.select_slider("Pontos acordados", options=ESCALA, value=rodada.mediana)
    if st.button("💾 Registrar no histórico"):
        registrar_decisao(HISTORICO, Historia(f"H{len(historico) + 1:02d}", titulo, descricao), final)
        st.success(f"Registrado com {final} pontos. A próxima estimativa já usa essa história como referência.")
        del st.session_state["resultado"]
