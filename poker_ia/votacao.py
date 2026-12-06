"""Análise da rodada de Planning Poker: votos do time + carta da IA."""

from dataclasses import dataclass, field
from statistics import median

from .escala import ESCALA, aproximar_carta, carta_valida, distancia_cartas


@dataclass
class ResultadoRodada:
    consenso: bool
    menor: int
    maior: int
    mediana: int
    devem_explicar: list[str]
    alertas: list[str] = field(default_factory=list)


def analisar_rodada(votos: dict[str, int], carta_ia: int | None = None) -> ResultadoRodada:
    """Aplica as regras do Planning Poker.

    - Consenso: todos os votos estão no máximo 1 carta de distância entre si.
    - Sem consenso: quem votou a menor e a maior carta explica seu raciocínio
      e o time vota de novo.
    - A IA é um "jogador extra": se a carta dela estiver 2+ posições longe da
      mediana do time, gera um alerta para discussão (ela NÃO decide).
    """
    if not votos:
        raise ValueError("É preciso ao menos um voto do time.")
    invalidos = [nome for nome, v in votos.items() if not carta_valida(v)]
    if invalidos:
        raise ValueError(f"Votos fora da escala {ESCALA}: {', '.join(invalidos)}")

    menor, maior = min(votos.values()), max(votos.values())
    mediana = aproximar_carta(median(votos.values()))
    consenso = distancia_cartas(menor, maior) <= 1

    devem_explicar = []
    alertas = []
    if not consenso:
        devem_explicar = [n for n, v in votos.items() if v in (menor, maior)]
        alertas.append(
            f"Divergência no time ({menor} a {maior} pontos): "
            f"{', '.join(devem_explicar)} devem explicar seus votos antes de nova rodada."
        )

    if carta_ia is not None and distancia_cartas(carta_ia, mediana) >= 2:
        direcao = "MAIOR" if carta_ia > mediana else "MENOR"
        alertas.append(
            f"A IA estimou {carta_ia}, bem {direcao} que a mediana do time ({mediana}). "
            "Leiam a justificativa e os riscos apontados pela IA antes de decidir."
        )

    return ResultadoRodada(consenso, menor, maior, mediana, devem_explicar, alertas)
