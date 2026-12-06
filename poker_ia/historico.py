"""Leitura e gravação do histórico de histórias já estimadas pelo time."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class Historia:
    id: str
    titulo: str
    descricao: str
    pontos: Optional[int] = None  # None = ainda não estimada

    @property
    def texto(self) -> str:
        return f"{self.titulo}. {self.descricao}"


def carregar_historias(caminho) -> list[Historia]:
    """Lê um CSV com colunas id,titulo,descricao[,pontos]."""
    historias = []
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            pontos = linha.get("pontos")
            historias.append(
                Historia(
                    id=linha["id"].strip(),
                    titulo=linha["titulo"].strip(),
                    descricao=linha["descricao"].strip(),
                    pontos=int(pontos) if pontos not in (None, "") else None,
                )
            )
    return historias


def registrar_decisao(caminho, historia: Historia, pontos_final: int) -> None:
    """Grava no histórico a estimativa FINAL decidida pelo time (decisão humana).

    Isso realimenta a base usada pelas próximas estimativas.
    """
    caminho = Path(caminho)
    novo_arquivo = not caminho.exists()
    with open(caminho, "a", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo)
        if novo_arquivo:
            escritor.writerow(["id", "titulo", "descricao", "pontos"])
        escritor.writerow([historia.id, historia.titulo, historia.descricao, pontos_final])
