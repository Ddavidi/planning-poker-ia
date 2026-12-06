"""Escala de Planning Poker (Fibonacci modificada) e funções auxiliares."""

ESCALA = [1, 2, 3, 5, 8, 13, 21]


def aproximar_carta(valor: float) -> int:
    """Retorna a carta da escala mais próxima de um valor numérico.

    Em caso de empate, escolhe a carta maior (postura conservadora em estimativas).
    """
    return min(ESCALA, key=lambda carta: (abs(carta - valor), -carta))


def distancia_cartas(a: int, b: int) -> int:
    """Quantas posições separam duas cartas na escala (ex.: 3 e 8 -> 2)."""
    return abs(ESCALA.index(a) - ESCALA.index(b))


def carta_valida(valor) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor in ESCALA
