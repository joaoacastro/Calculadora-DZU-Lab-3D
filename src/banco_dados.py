import json
import sys
from pathlib import Path


def obter_pasta_projeto() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


PASTA_PROJETO = obter_pasta_projeto()
PASTA_DADOS = PASTA_PROJETO / "data"


def carregar_dados(nome_arquivo: str) -> dict:
    caminho = PASTA_DADOS / nome_arquivo
    if not caminho.is_file():
        raise FileNotFoundError(
            f"Não foi possível encontrar o arquivo de dados:\n{caminho}\n\n"
            "Verifique se a pasta 'data' está ao lado do programa."
        )
    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except json.JSONDecodeError as erro:
        raise ValueError(
            f"O arquivo '{nome_arquivo}' contém JSON inválido. "
            f"Verifique a formatação. Detalhe: {erro}"
        ) from erro


def salvar_dados(nome_arquivo: str, dados: dict) -> None:
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    caminho = PASTA_DADOS / nome_arquivo
    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


def listar_filamentos() -> list:
    return carregar_dados("filamentos.json")["filamentos"]


def listar_impressoras() -> list:
    return carregar_dados("impressoras.json")["impressoras"]


def carregar_configuracoes() -> dict:
    return carregar_dados("configuracoes.json")


def buscar_impressora(nome: str) -> dict:
    for impressora in listar_impressoras():
        if impressora["nome"] == nome:
            return impressora
    raise ValueError(f"Impressora não encontrada: {nome}")


def buscar_filamento(nome: str) -> dict:
    for filamento in listar_filamentos():
        if filamento["nome"] == nome:
            return filamento
    raise ValueError(f"Filamento não encontrado: {nome}")
