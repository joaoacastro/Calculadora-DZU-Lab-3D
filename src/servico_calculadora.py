
from src.calculos import (
    calcular_custo_material,
    calcular_custo_energia,
    calcular_depreciacao_hora,
    calcular_custo_depreciacao,
    calcular_custo_falhas,
    calcular_custo_acabamento,
    calcular_custo_producao,
    calcular_custo_administrativo,
    calcular_preco_venda
)

from src.banco_dados import (
    buscar_filamento,
    buscar_impressora,
    carregar_configuracoes
)


def calcular_orcamento(
    nome_filamento: str,
    nome_impressora: str,
    peso_gramas: float,
    tempo_horas: float,
    quantidade: int = 1,
    comprimento_metros: float = 0,
    lucro_percentual: float = None
) -> dict:

    """
    Calcula o orçamento completo de uma impressão 3D.

    Peso, comprimento e tempo representam a impressão inteira,
    mesmo quando várias peças são produzidas na mesma mesa.
    """

    if peso_gramas <= 0:
        raise ValueError("O peso deve ser maior que zero.")

    if tempo_horas <= 0:
        raise ValueError("O tempo deve ser maior que zero.")

    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    if comprimento_metros < 0:
        raise ValueError("O comprimento não pode ser negativo.")

    # 1. Carregar dados
    filamento = buscar_filamento(nome_filamento)
    impressora = buscar_impressora(nome_impressora)
    configuracoes = carregar_configuracoes()

    energia = configuracoes["energia"]
    administrativos = configuracoes["custos_administrativos"]
    producao_config = configuracoes["producao"]

    # 2. Custo do material
    preco_quilo = filamento["preco_quilo"]
    metros_por_quilo = filamento["metros_por_quilo"]

    custo_material = calcular_custo_material(
        preco_quilo,
        peso_gramas
    )

    custo_por_metro = preco_quilo / metros_por_quilo

    custo_por_comprimento = (
        custo_por_metro * comprimento_metros
    )

    # 3. Custo de energia
    custo_energia = calcular_custo_energia(
        impressora["potencia_watts"],
        tempo_horas,
        energia["valor_kwh"]
    )

    # 4. Recuperação do investimento
    taxa_hora = calcular_depreciacao_hora(
        impressora["valor_aquisicao"],
        impressora["horas_por_dia"],
        impressora["dias_por_mes"],
        impressora["meses_retorno"]
    )

    retorno_investimento = calcular_custo_depreciacao(
        taxa_hora,
        tempo_horas
    )

    # Custo de manutenção conforme a lógica da planilha
    custo_manutencao = taxa_hora

    # 5. Falhas e acabamento
    custo_falhas = calcular_custo_falhas(
        custo_material,
        impressora["percentual_falhas"]
    )

    custo_acabamento = calcular_custo_acabamento(
        custo_material,
        producao_config["percentual_acabamento"]
    )

    # 6. Fixação e consumíveis
    custo_fixacao = producao_config["custo_fixacao"]

    horas_anuais = (
        impressora["horas_por_dia"]
        * impressora["dias_por_mes"]
        * impressora["meses_retorno"]
    )

    total_consumiveis = sum(
        item["valor"]
        for item in configuracoes["consumiveis"]
    )

    custo_consumiveis = total_consumiveis / horas_anuais

    # 7. Subtotal de produção
    subtotal_producao = calcular_custo_producao(
        custo_material=custo_material,
        custo_energia=custo_energia,
        custo_manutencao=custo_manutencao,
        custo_falhas=custo_falhas,
        custo_acabamento=custo_acabamento,
        custo_fixacao=custo_fixacao,
        custo_consumiveis=custo_consumiveis
    )

    # 8. Custos administrativos
    despesas_mensais = (
        administrativos["dominio"]
        + administrativos["internet"]
        + administrativos["site"]
        + administrativos["propaganda"]
    )

    subtotal_administrativo = calcular_custo_administrativo(
        modelagem=administrativos["modelagem"],
        embalagem=administrativos["embalagem"],
        frete=administrativos["frete"],
        despesas_mensais=despesas_mensais,
        tempo_impressao_horas=tempo_horas
    )

    # 9. Custo total da impressão inteira
    custo_total = (
        subtotal_administrativo
        + subtotal_producao
        + retorno_investimento
    )

    # 10. Formação do preço de venda
    if lucro_percentual is None:
        lucro_percentual = configuracoes["lucro_percentual"]

    resultado_venda = calcular_preco_venda(
        custo_total,
        lucro_percentual
    )

    # 11. Rateio por quantidade de peças
    custo_unitario = custo_total / quantidade
    lucro_unitario = resultado_venda["lucro"] / quantidade
    venda_unitaria = resultado_venda["preco_venda"] / quantidade

    return {
        "filamento": nome_filamento,
        "impressora": nome_impressora,

        "peso_gramas": peso_gramas,
        "comprimento_metros": comprimento_metros,
        "tempo_horas": tempo_horas,
        "quantidade": quantidade,

        "custos": {
            "material": custo_material,
            "energia": custo_energia,
            "manutencao": custo_manutencao,
            "falhas": custo_falhas,
            "acabamento": custo_acabamento,
            "fixacao": custo_fixacao,
            "consumiveis": custo_consumiveis,
            "administrativo": subtotal_administrativo,
            "retorno_investimento": retorno_investimento,
            "subtotal_producao": subtotal_producao
        },

        "indicadores": {
            "custo_por_metro": custo_por_metro,
            "custo_por_comprimento": custo_por_comprimento,
            "depreciacao_hora": taxa_hora,
            "consumo_kwh": (
                impressora["potencia_watts"] / 1000
            ) * tempo_horas
        },

        # Valores unitários
        "custo_total_unitario": custo_unitario,
        "lucro_unitario": lucro_unitario,
        "preco_venda_unitario": venda_unitaria,

        # Valores totais da impressão
        "custo_total_quantidade": custo_total,
        "lucro_total": resultado_venda["lucro"],
        "preco_venda_total": resultado_venda["preco_venda"]
    }
