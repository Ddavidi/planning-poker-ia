"""Testes automatizados. A IA é substituída por um cliente falso (dublê de teste),
então os testes rodam sem internet e sem chave de API."""

import json
from pathlib import Path

import pytest

from poker_ia import (
    Historia,
    RespostaInvalida,
    analisar_rodada,
    aproximar_carta,
    buscar_similares,
    carregar_historias,
    distancia_cartas,
    estimar_com_ia,
    estimativa_base,
    registrar_decisao,
    validar_resposta,
)

DADOS = Path(__file__).parent.parent / "dados"


@pytest.fixture
def historico():
    return carregar_historias(DADOS / "historico.csv")


class ClienteFalso:
    """Simula o modelo de linguagem devolvendo respostas pré-definidas, em sequência."""

    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.prompts = []

    def gerar(self, prompt):
        self.prompts.append(prompt)
        return self.respostas.pop(0)


def resposta(**campos):
    base = {"pontos": 8, "confianca": "media", "justificativa": "Parecida com H11.", "historias_referencia": ["H11"]}
    base.update(campos)
    return json.dumps(base)


# ------------------------------------------------------------------ escala
def test_aproxima_para_carta_mais_proxima():
    assert aproximar_carta(4) == 5  # empate 3/5 -> conservador
    assert aproximar_carta(6) == 5
    assert aproximar_carta(100) == 21


def test_distancia_entre_cartas():
    assert distancia_cartas(3, 8) == 2


# ------------------------------------------------------------------ similaridade
def test_pagamento_cartao_e_parecido_com_pix(historico):
    nova = Historia("N", "Pagamento de multa com cartão", "Pagar multa com cartão de crédito com baixa automática")
    assert buscar_similares(nova, historico, k=1)[0][0].id == "H11"


def test_estimativa_base_sem_similares_retorna_none():
    assert estimativa_base([]) is None


# ------------------------------------------------------------------ regras do planning poker
def test_consenso_quando_votos_vizinhos():
    r = analisar_rodada({"a": 3, "b": 5, "c": 5})
    assert r.consenso and r.alertas == []


def test_divergencia_pede_explicacao_dos_extremos():
    r = analisar_rodada({"a": 2, "b": 5, "c": 13})
    assert not r.consenso
    assert set(r.devem_explicar) == {"a", "c"}


def test_alerta_quando_ia_diverge_do_time():
    r = analisar_rodada({"a": 3, "b": 3}, carta_ia=13)
    assert any("IA estimou 13" in a for a in r.alertas)


def test_voto_fora_da_escala_e_rejeitado():
    with pytest.raises(ValueError):
        analisar_rodada({"a": 4})


# ------------------------------------------------------------------ validação da resposta da IA
def test_resposta_valida_e_aceita():
    est = validar_resposta(json.loads(resposta()), {"H11"})
    assert est.pontos == 8 and est.alertas == []


def test_carta_fora_da_escala_e_ajustada():
    est = validar_resposta(json.loads(resposta(pontos=7)), {"H11"})
    assert est.pontos == 8 and est.alertas


def test_historia_inventada_e_detectada():
    est = validar_resposta(json.loads(resposta(historias_referencia=["H11", "H99"])), {"H11"})
    assert est.historias_referencia == ["H11"]
    assert any("alucinação" in a for a in est.alertas)


def test_historia_grande_sem_divisao_gera_alerta():
    est = validar_resposta(json.loads(resposta(pontos=13)), {"H11"})
    assert any("13+" in a for a in est.alertas)


def test_sem_justificativa_e_invalida():
    with pytest.raises(RespostaInvalida):
        validar_resposta({"pontos": 3, "justificativa": ""}, set())


# ------------------------------------------------------------------ fluxo completo com IA simulada
def test_prompt_inclui_historias_de_referencia(historico):
    cliente = ClienteFalso(resposta())
    nova = Historia("N02", "Pagamento de multa com cartão", "Pagar multa com cartão de crédito")
    est, similares = estimar_com_ia(nova, historico, cliente)
    assert "[H11]" in cliente.prompts[0]
    assert est.pontos == 8


def test_tenta_novamente_quando_ia_responde_lixo(historico):
    cliente = ClienteFalso("desculpe, não sei", resposta(pontos=5))
    est, _ = estimar_com_ia(Historia("N", "Teste", "Busca de livros"), historico, cliente)
    assert est.pontos == 5 and len(cliente.prompts) == 2


def test_desiste_apos_tentativas(historico):
    cliente = ClienteFalso("x", "y")
    with pytest.raises(RespostaInvalida):
        estimar_com_ia(Historia("N", "Teste", "Busca"), historico, cliente)


# ------------------------------------------------------------------ registro da decisão humana
def test_registrar_decisao_realimenta_historico(tmp_path):
    arquivo = tmp_path / "hist.csv"
    registrar_decisao(arquivo, Historia("H50", "Nova", "Desc"), 5)
    assert carregar_historias(arquivo)[0].pontos == 5


# ------------------------------------------------------------------ troca automática de modelo descontinuado
def test_gemini_usa_modelo_sugerido_quando_antigo_foi_descontinuado(monkeypatch):
    from poker_ia import ia

    class Resp:
        def __init__(self, status, texto="", corpo=None):
            self.status_code, self.text, self._corpo = status, texto, corpo

        def json(self):
            return self._corpo

    chamadas = []

    def post_falso(url, **_):
        chamadas.append(url)
        if "modelo-velho" in url:
            return Resp(404, '{"message": "no longer available. Please update your code to use models/modelo-novo for"}')
        return Resp(200, corpo={"candidates": [{"content": {"parts": [{"text": "{}"}]}}]})

    monkeypatch.setattr(ia.requests, "post", post_falso)
    cliente = ia.ClienteGemini(chave="x", modelo="modelo-velho")
    assert cliente.gerar("oi") == "{}"
    assert cliente.modelo == "modelo-novo" and len(chamadas) == 2


def test_espera_e_tenta_de_novo_quando_limite_por_minuto(monkeypatch):
    from poker_ia import ia

    class Resp:
        def __init__(self, status, texto=""):
            self.status_code, self.text = status, texto

    respostas = [Resp(429, '{"retryDelay": "2s"}'), Resp(200)]
    esperas = []
    monkeypatch.setattr(ia.time, "sleep", esperas.append)
    assert ia._post_com_espera(lambda: respostas.pop(0)).status_code == 200
    assert esperas == [3.0]
