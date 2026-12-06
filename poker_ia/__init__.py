"""Planning Poker IA — um 'jogador IA' que estima histórias por analogia ao histórico do time."""

from .escala import ESCALA, aproximar_carta, distancia_cartas
from .historico import Historia, carregar_historias, registrar_decisao
from .ia import EstimativaIA, RespostaInvalida, criar_cliente, estimar_com_ia, montar_prompt, validar_resposta
from .similaridade import buscar_similares, estimativa_base
from .votacao import ResultadoRodada, analisar_rodada

__all__ = [
    "ESCALA", "aproximar_carta", "distancia_cartas",
    "Historia", "carregar_historias", "registrar_decisao",
    "EstimativaIA", "RespostaInvalida", "criar_cliente", "estimar_com_ia", "montar_prompt", "validar_resposta",
    "buscar_similares", "estimativa_base",
    "ResultadoRodada", "analisar_rodada",
]
