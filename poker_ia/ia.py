"""Participação da IA: o "jogador IA" do Planning Poker.

Fluxo:
  1. As histórias mais parecidas do histórico (similaridade.py) entram no prompt
     como exemplos já estimados pelo time (estimativa por analogia).
  2. O modelo de linguagem devolve um JSON com carta, justificativa, riscos,
     dependências e perguntas para o Product Owner.
  3. A resposta é VALIDADA: carta fora da escala, campos faltando ou histórias de
     referência inexistentes (alucinação) geram alertas ou nova tentativa.
"""

import json
import os
import re
import time
from dataclasses import dataclass, field

import requests

from .escala import ESCALA, aproximar_carta, carta_valida
from .historico import Historia
from .similaridade import buscar_similares

PROMPT_SISTEMA = """Você é um desenvolvedor experiente participando de uma sessão de Planning Poker de um time Scrum.
Estime o esforço relativo da NOVA história em story points usando APENAS a escala {escala}.
Baseie-se principalmente na comparação com as histórias de referência que o time já estimou.
Avalie também se a história é clara e testável (critérios INVEST); se estiver vaga, diga isso nas perguntas ao PO.
Se a estimativa for 13 ou mais, sugira como dividir a história em histórias menores.

Responda SOMENTE com um JSON válido, sem texto fora dele, neste formato:
{{
  "pontos": <inteiro da escala>,
  "confianca": "baixa" | "media" | "alta",
  "justificativa": "<2 a 4 frases comparando com as histórias de referência>",
  "historias_referencia": ["<ids das histórias de referência que você usou>"],
  "riscos": ["<riscos técnicos ou de negócio>"],
  "dependencias": ["<o que precisa existir antes / integrações>"],
  "perguntas_para_o_po": ["<dúvidas que precisam ser esclarecidas>"],
  "sugestao_divisao": ["<histórias menores, apenas se pontos >= 13>"]
}}"""

MODELO_GEMINI_PADRAO = "gemini-3.5-flash-lite"

CAMPOS_LISTA = ["historias_referencia", "riscos", "dependencias", "perguntas_para_o_po", "sugestao_divisao"]


@dataclass
class EstimativaIA:
    pontos: int
    confianca: str
    justificativa: str
    historias_referencia: list[str]
    riscos: list[str]
    dependencias: list[str]
    perguntas_para_o_po: list[str]
    sugestao_divisao: list[str]
    alertas: list[str] = field(default_factory=list)  # problemas detectados na validação
    prompt: str = ""  # guardado para transparência na demonstração


class RespostaInvalida(Exception):
    pass


# ----------------------------------------------------------------------------- prompt

def montar_prompt(historia: Historia, similares) -> str:
    linhas = [PROMPT_SISTEMA.format(escala=ESCALA), "", "HISTÓRIAS DE REFERÊNCIA (já estimadas pelo time):"]
    for h, sim in similares:
        linhas.append(f"- [{h.id}] {h.titulo} — {h.descricao} => {h.pontos} pontos (similaridade {sim:.2f})")
    if not similares:
        linhas.append("- (nenhuma história parecida encontrada; estime com base na sua experiência e reduza a confiança)")
    linhas += ["", "NOVA HISTÓRIA A ESTIMAR:", f"[{historia.id}] {historia.titulo} — {historia.descricao}"]
    return "\n".join(linhas)


# ----------------------------------------------------------------------------- validação

def extrair_json(texto: str) -> dict:
    """Aceita JSON puro ou dentro de bloco ```json ... ```."""
    texto = texto.strip()
    bloco = re.search(r"\{.*\}", texto, re.DOTALL)
    if not bloco:
        raise RespostaInvalida("A IA não retornou um JSON.")
    try:
        return json.loads(bloco.group(0))
    except json.JSONDecodeError as erro:
        raise RespostaInvalida(f"JSON mal formado: {erro}") from erro


def validar_resposta(dados: dict, ids_validos: set[str]) -> EstimativaIA:
    """Confere a resposta da IA. Erros graves -> exceção; problemas leves -> alertas."""
    alertas = []

    pontos = dados.get("pontos")
    if isinstance(pontos, str) and pontos.strip().isdigit():
        pontos = int(pontos.strip())
    if isinstance(pontos, float):
        pontos = int(pontos) if pontos.is_integer() else pontos
    if not isinstance(pontos, (int, float)) or isinstance(pontos, bool):
        raise RespostaInvalida(f"Campo 'pontos' ausente ou inválido: {dados.get('pontos')!r}")
    if not carta_valida(pontos):
        ajustado = aproximar_carta(pontos)
        alertas.append(f"A IA respondeu {pontos}, que não está na escala; ajustado para {ajustado}.")
        pontos = ajustado

    if not str(dados.get("justificativa", "")).strip():
        raise RespostaInvalida("A IA não justificou a estimativa.")

    confianca = str(dados.get("confianca", "")).lower().replace("é", "e")
    if confianca not in ("baixa", "media", "alta"):
        alertas.append(f"Confiança '{dados.get('confianca')}' não reconhecida; considerada 'baixa'.")
        confianca = "baixa"

    listas = {}
    for campo in CAMPOS_LISTA:
        valor = dados.get(campo) or []
        if isinstance(valor, str):
            valor = [valor]
        listas[campo] = [str(v) for v in valor]

    inventadas = [i for i in listas["historias_referencia"] if i not in ids_validos]
    if inventadas:
        alertas.append(
            f"A IA citou histórias que não existem no histórico ({', '.join(inventadas)}) — possível alucinação; removidas."
        )
        listas["historias_referencia"] = [i for i in listas["historias_referencia"] if i in ids_validos]

    if pontos >= 13 and not listas["sugestao_divisao"]:
        alertas.append("História grande (13+) sem sugestão de divisão: considerem quebrá-la.")

    return EstimativaIA(
        pontos=pontos,
        confianca=confianca,
        justificativa=str(dados["justificativa"]).strip(),
        alertas=alertas,
        **listas,
    )


# ----------------------------------------------------------------------------- clientes LLM

def _post_com_espera(enviar, tentativas: int = 3, espera_padrao: float = 20.0):
    """Executa a requisição; se a API responder 429 (limite de requisições por minuto,
    comum no plano gratuito), espera o tempo indicado e tenta de novo."""
    resp = enviar()
    for _ in range(tentativas):
        if resp.status_code != 429 or "per day" in resp.text.lower():
            break
        atraso = re.search(r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"', resp.text)
        segundos = min(float(atraso.group(1)) + 1, 60) if atraso else espera_padrao
        print(f"[aviso] Limite de requisições atingido; aguardando {segundos:.0f}s...")
        time.sleep(segundos)
        resp = enviar()
    return resp


class ClienteGemini:
    """Google Gemini via REST (há chave gratuita em https://aistudio.google.com/apikey)."""

    def __init__(self, chave: str | None = None, modelo: str | None = None):
        self.chave = chave or os.getenv("GEMINI_API_KEY")
        self.modelo = modelo or os.getenv("GEMINI_MODEL") or MODELO_GEMINI_PADRAO
        if not self.chave:
            raise ValueError("Defina a variável GEMINI_API_KEY com sua chave do Google AI Studio.")

    def _chamar(self, prompt: str):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.modelo}:generateContent"
        corpo = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }
        return requests.post(url, params={"key": self.chave}, json=corpo, timeout=60)

    def gerar(self, prompt: str) -> str:
        resp = _post_com_espera(lambda: self._chamar(prompt))
        if resp.status_code == 404:
            # Modelos são descontinuados com frequência; a API costuma indicar o substituto
            # na mensagem de erro ("use models/<novo-modelo>"). Tentamos uma vez com ele.
            sugerido = re.search(r"use models/([\w.\-]+)", resp.text)
            if sugerido and sugerido.group(1) != self.modelo:
                print(f"[aviso] Modelo '{self.modelo}' indisponível; usando '{sugerido.group(1)}'.")
                self.modelo = sugerido.group(1)
                resp = _post_com_espera(lambda: self._chamar(prompt))
        if resp.status_code != 200:
            raise RuntimeError(f"Erro da API Gemini ({resp.status_code}): {resp.text[:300]}")
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


class ClienteOpenAICompativel:
    """Qualquer API no padrão OpenAI (OpenAI, Groq, OpenRouter...)."""

    def __init__(self, chave: str | None = None, modelo: str | None = None, url_base: str | None = None):
        self.chave = chave or os.getenv("OPENAI_API_KEY")
        self.modelo = modelo or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.url_base = (url_base or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        if not self.chave:
            raise ValueError("Defina a variável OPENAI_API_KEY.")

    def gerar(self, prompt: str) -> str:
        resp = _post_com_espera(lambda: requests.post(
            f"{self.url_base}/chat/completions",
            headers={"Authorization": f"Bearer {self.chave}"},
            json={
                "model": self.modelo,
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=60,
        ))
        if resp.status_code != 200:
            raise RuntimeError(f"Erro da API ({resp.status_code}): {resp.text[:300]}")
        return resp.json()["choices"][0]["message"]["content"]


def criar_cliente():
    """Escolhe o provedor conforme as variáveis de ambiente disponíveis."""
    if os.getenv("GEMINI_API_KEY"):
        return ClienteGemini()
    if os.getenv("OPENAI_API_KEY"):
        return ClienteOpenAICompativel()
    raise ValueError("Nenhuma chave de IA configurada (GEMINI_API_KEY ou OPENAI_API_KEY).")


# ----------------------------------------------------------------------------- orquestração

def estimar_com_ia(historia: Historia, historico: list[Historia], cliente, k: int = 4, tentativas: int = 2):
    """Pede a estimativa ao modelo, validando a resposta e tentando de novo se vier inválida."""
    similares = buscar_similares(historia, historico, k=k)
    prompt = montar_prompt(historia, similares)
    ids_validos = {h.id for h in historico}

    ultimo_erro = None
    for _ in range(tentativas):
        try:
            estimativa = validar_resposta(extrair_json(cliente.gerar(prompt)), ids_validos)
            estimativa.prompt = prompt
            return estimativa, similares
        except RespostaInvalida as erro:
            ultimo_erro = erro
    raise RespostaInvalida(f"A IA não produziu resposta válida após {tentativas} tentativas: {ultimo_erro}")
