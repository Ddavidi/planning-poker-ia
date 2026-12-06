"""Busca de histórias semelhantes (TF-IDF + cosseno) e estimativa base SEM IA.

Esta parte é determinística: serve para (1) escolher os exemplos que vão no
prompt da IA e (2) gerar uma estimativa de referência para comparar com a IA.
"""

import math
import re
import unicodedata
from collections import Counter

from .escala import aproximar_carta
from .historico import Historia

STOPWORDS = set(
    """a o as os um uma uns umas de do da dos das em no na nos nas por para pelo pela
    com sem e ou que se ao aos à às como quero eu meu minha meus minhas seu sua
    ser ter é são foi pode sistema usuario aluno nao mais para via quando""".split()
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def tokenizar(texto: str) -> list[str]:
    palavras = re.findall(r"[a-z0-9]+", _normalizar(texto))
    # "radical" simplificado: corta plural/terminações comuns para aproximar variações
    tokens = []
    for p in palavras:
        if p in STOPWORDS or len(p) < 3:
            continue
        tokens.append(p[:6])
    return tokens


def _vetor_tfidf(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    contagem = Counter(tokens)
    return {t: (c / len(tokens)) * idf.get(t, 0.0) for t, c in contagem.items()} if tokens else {}


def _cosseno(a: dict[str, float], b: dict[str, float]) -> float:
    produto = sum(v * b.get(t, 0.0) for t, v in a.items())
    norma = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return produto / norma if norma else 0.0


def buscar_similares(historia: Historia, historico: list[Historia], k: int = 3):
    """Retorna até k pares (historia_do_historico, similaridade 0..1), do mais parecido ao menos."""
    base = [h for h in historico if h.pontos is not None and h.id != historia.id]
    docs = [tokenizar(h.texto) for h in base]
    n = len(docs)
    df = Counter(t for doc in docs for t in set(doc))
    idf = {t: math.log((1 + n) / (1 + d)) + 1 for t, d in df.items()}

    alvo = _vetor_tfidf(tokenizar(historia.texto), idf)
    pontuados = [(h, _cosseno(alvo, _vetor_tfidf(doc, idf))) for h, doc in zip(base, docs)]
    pontuados.sort(key=lambda par: par[1], reverse=True)
    return [(h, round(s, 3)) for h, s in pontuados[:k] if s > 0]


def estimativa_base(similares) -> int | None:
    """Estimativa sem IA: média dos pontos das histórias similares, ponderada pela similaridade."""
    if not similares:
        return None
    peso_total = sum(s for _, s in similares)
    media = sum(h.pontos * s for h, s in similares) / peso_total
    return aproximar_carta(media)
