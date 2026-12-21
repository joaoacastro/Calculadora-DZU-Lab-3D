def calcular_custo_material(preco_quilo: float, peso_gramas: float) -> float:
    """Calcula o custo do filamento utilizado na impressão."""
    if preco_quilo < 0 or peso_gramas < 0:
        raise ValueError("Os valores não podem ser negativos.")

    return (preco_quilo / 1000) * peso_gramas


def calcular_custo_energia(
    potencia_watts: float, tempo_horas: float, valor_kwh: float
) -> float:
    """Calcula o custo de energia elétrica da impressão."""
    if potencia_watts < 0 or tempo_horas < 0 or valor_kwh < 0:
        raise ValueError("Os valores não podem ser negativos.")

    consumo_kwh = (potencia_watts / 1000) * tempo_horas

    return consumo_kwh * valor_kwh


def calcular_depreciacao_hora(
    valor_impressora: float,
    horas_por_dia: float,
    dias_por_mes: float,
    meses_retorno: float,
) -> float:
    """Calcula quanto a impressora precisa recuperar por hora."""
    if valor_impressora < 0:
        raise ValueError("O valor da impressora não pode ser negativo.")

    if horas_por_dia <= 0 or dias_por_mes <= 0 or meses_retorno <= 0:
        raise ValueError("Os parâmetros de utilização devem ser maiores que zero.")

    horas_totais = horas_por_dia * dias_por_mes * meses_retorno

    return valor_impressora / horas_totais


def calcular_custo_depreciacao(depreciacao_hora: float, tempo_horas: float) -> float:
    """Calcula a depreciação correspondente ao tempo de impressão."""
    if depreciacao_hora < 0 or tempo_horas < 0:
        raise ValueError("Os valores não podem ser negativos.")

    return depreciacao_hora * tempo_horas

def calcular_custo_falhas(
    custo_material: float,
    percentual_falhas: float
) -> float:
    """Calcula a provisão para falhas de impressão."""
    if custo_material < 0 or percentual_falhas < 0:
        raise ValueError("Os valores não podem ser negativos.")

    return custo_material * (percentual_falhas / 100)


def calcular_custo_acabamento(
    custo_material: float,
    percentual: float = 10.0
) -> float:
    """Calcula o custo de acabamento."""
    if custo_material < 0 or percentual < 0:
        raise ValueError("Os valores não podem ser negativos.")

    return custo_material * (percentual / 100)


def calcular_custo_producao(
    custo_material: float,
    custo_energia: float,
    custo_manutencao: float,
    custo_falhas: float,
    custo_acabamento: float,
    custo_fixacao: float,
    custo_consumiveis: float
) -> float:
    """Soma todos os custos diretos e operacionais da produção."""

    valores = [
        custo_material,
        custo_energia,
        custo_manutencao,
        custo_falhas,
        custo_acabamento,
        custo_fixacao,
        custo_consumiveis
    ]

    if any(valor < 0 for valor in valores):
        raise ValueError("Os custos não podem ser negativos.")

    return sum(valores)


def calcular_custo_administrativo(
    modelagem: float,
    embalagem: float,
    frete: float,
    despesas_mensais: float,
    tempo_impressao_horas: float
) -> float:
    """
    Calcula os custos administrativos.

    Segue a lógica da planilha:
    (despesas mensais / 30) / tempo de impressão
    """

    valores = [modelagem, embalagem, frete, despesas_mensais]

    if any(valor < 0 for valor in valores):
        raise ValueError("Os valores não podem ser negativos.")

    if tempo_impressao_horas <= 0:
        raise ValueError("O tempo de impressão deve ser maior que zero.")

    despesas_rateadas = (despesas_mensais / 30) / tempo_impressao_horas

    return modelagem + embalagem + frete + despesas_rateadas


def calcular_preco_venda(
    custo_total: float,
    lucro_percentual: float
) -> dict:
    """Calcula preço de venda, lucro e saldo."""

    if custo_total < 0 or lucro_percentual < 0:
        raise ValueError("Os valores não podem ser negativos.")

    lucro = custo_total * (lucro_percentual / 100)
    preco_venda = custo_total + lucro

    return {
        "custo_total": custo_total,
        "lucro": lucro,
        "preco_venda": preco_venda
    }
