"""Avaliação da qualidade das estimativas (validação "leave-one-out").

Para cada história do histórico, finge que ela é nova, estima usando as DEMAIS
e compara com os pontos que o time realmente deu.

Métricas:
  - acerto exato: mesma carta que o time
  - acerto ±1 carta: no máximo uma carta de distância (ex.: 3 vs 5)
  - erro médio em cartas: média da distância na escala

Uso:
  python avaliar.py            # só a estimativa base (sem IA, não precisa de chave)
  python avaliar.py --ia       # também avalia a IA (precisa de GEMINI_API_KEY)
"""

import argparse
import time

from poker_ia import carregar_historias, distancia_cartas, estimativa_base, buscar_similares


def metricas(pares):
    pares = [(p, r) for p, r in pares if p is not None]
    if not pares:
        return {"n": 0}
    dist = [distancia_cartas(p, r) for p, r in pares]
    return {
        "n": len(pares),
        "acerto_exato": sum(d == 0 for d in dist) / len(dist),
        "acerto_mais_menos_1": sum(d <= 1 for d in dist) / len(dist),
        "erro_medio_cartas": sum(dist) / len(dist),
    }


def imprimir(nome, m):
    if not m["n"]:
        print(f"{nome}: sem estimativas")
        return
    print(
        f"{nome:<10} n={m['n']:>2} | exato {m['acerto_exato']:.0%} | "
        f"±1 carta {m['acerto_mais_menos_1']:.0%} | erro médio {m['erro_medio_cartas']:.2f} cartas"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ia", action="store_true", help="avaliar também a IA")
    parser.add_argument("--historico", default="dados/historico.csv")
    args = parser.parse_args()

    historico = carregar_historias(args.historico)
    cliente = None
    if args.ia:
        from poker_ia import criar_cliente, estimar_com_ia

        cliente = criar_cliente()

    pares_base, pares_ia = [], []
    print(f"{'id':<4} {'real':>4} {'base':>4} {'ia':>4}  título")
    for h in historico:
        outros = [o for o in historico if o.id != h.id]
        base = estimativa_base(buscar_similares(h, outros, k=3))
        ia = None
        if cliente:
            try:
                ia = estimar_com_ia(h, outros, cliente)[0].pontos
            except Exception as erro:  # registra e segue
                print(f"   ! IA falhou em {h.id}: {erro}")
            time.sleep(7)  # ~8 chamadas por minuto: fica abaixo do limite do plano gratuito
        pares_base.append((base, h.pontos))
        pares_ia.append((ia, h.pontos))
        print(f"{h.id:<4} {h.pontos:>4} {str(base or '-'):>4} {str(ia or '-'):>4}  {h.titulo}")

    print()
    imprimir("Base", metricas(pares_base))
    if cliente:
        imprimir("IA", metricas(pares_ia))
        # comparação justa: base avaliada só nas histórias em que a IA respondeu
        respondidas = [b for b, i in zip(pares_base, pares_ia) if i[0] is not None]
        if len(respondidas) < len(pares_base):
            imprimir("Base*", metricas(respondidas))
            print("* base calculada apenas nas mesmas histórias em que a IA respondeu")


if __name__ == "__main__":
    main()
