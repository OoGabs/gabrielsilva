# Gabriel Alves da Silva, 10749997
# Ryan Matias dos Santos Alves, 10752963
# Julia Rodrigues Lisboa, 10743718
#==========================================
import math
import random
import datetime
import statistics
import locale

# Configurar locale para padrão brasileiro
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')
    except locale.Error:
        locale.setlocale(locale.LC_ALL, '')



# Funções

def formatar_moeda(valor):
    """Formata valor no padrão monetário brasileiro."""
    try:
        return locale.currency(valor, grouping=True, symbol='R$')
    except Exception:
        return f"R$ {valor:_.2f}".replace('.', ',').replace('_', '.')


def converter_taxa(taxa_anual_pct):
    """Converte taxa anual (%) para taxa mensal composta."""
    taxa_anual = taxa_anual_pct / 100
    taxa_mensal = (1 + taxa_anual) ** (1 / 12) - 1
    return taxa_mensal


def calcular_total_investido(capital, aporte, meses):
    """Calcula o total de capital aportado (sem rendimento)."""
    return capital + (aporte * meses)


def calcular_montante_composto(capital, aporte, taxa_mensal, meses):
    """
    Calcula montante com juros compostos e aportes mensais.
    Fórmula: M = C*(1+i)^n + PMT * [((1+i)^n - 1) / i]
    """
    fator = (1 + taxa_mensal) ** meses
    montante_capital = capital * fator
    montante_aportes = aporte * ((fator - 1) / taxa_mensal)
    return montante_capital + montante_aportes


def calcular_aliquota_ir(meses):
    """Retorna a alíquota de IR conforme tabela regressiva (prazo em meses → dias)."""
    dias = meses * 30
    aliquota = (dias <= 180) * 0.225 + \
               (181 <= dias <= 360) * 0.20 + \
               (361 <= dias <= 720) * 0.175 + \
               (dias > 720) * 0.15
    return aliquota


def calcular_cdb(capital, aporte, meses, cdi_anual_pct, percentual_cdb_pct):
    """
    Calcula o valor líquido final do CDB.
    - Aplica percentual do CDI informado.
    - Aplica juros compostos.
    - Desconta IR regressivo apenas sobre o lucro.
    """
    taxa_cdi_mensal = converter_taxa(cdi_anual_pct)
    taxa_cdb_mensal = taxa_cdi_mensal * (percentual_cdb_pct / 100)

    total_investido = calcular_total_investido(capital, aporte, meses)
    montante_bruto = calcular_montante_composto(capital, aporte, taxa_cdb_mensal, meses)

    lucro_bruto = montante_bruto - total_investido
    aliquota = calcular_aliquota_ir(meses)
    imposto = lucro_bruto * aliquota
    montante_liquido = montante_bruto - imposto

    return montante_liquido


def calcular_lci(capital, aporte, meses, cdi_anual_pct, percentual_lci_pct):
    """
    Calcula o valor final da LCI/LCA.
    - Aplica percentual do CDI informado.
    - Juros compostos.
    - Isento de IR.
    """
    taxa_cdi_mensal = converter_taxa(cdi_anual_pct)
    taxa_lci_mensal = taxa_cdi_mensal * (percentual_lci_pct / 100)

    montante = calcular_montante_composto(capital, aporte, taxa_lci_mensal, meses)
    return montante


def calcular_poupanca(capital, aporte, meses):
    """
    Calcula o valor final da Poupança.
    - Rendimento fixo de 0,5% ao mês.
    - Juros compostos.
    """
    taxa_mensal = 0.005
    montante = calcular_montante_composto(capital, aporte, taxa_mensal, meses)
    return montante


def calcular_fii(capital, aporte, meses, rentabilidade_mensal_pct):
    """
    Simula o FII com risco de mercado.
    - Gera 5 cenários independentes com variação aleatória ±3%.
    - Calcula média, mediana e desvio padrão.
    - Retorna (media, mediana, desvio_padrao, lista_valores).
    """
    taxa_base = rentabilidade_mensal_pct / 100

# 5 cálculos independentes (sem laços — expansão explícita)
    variacao1 = random.uniform(-0.03, 0.03)
    variacao2 = random.uniform(-0.03, 0.03)
    variacao3 = random.uniform(-0.03, 0.03)
    variacao4 = random.uniform(-0.03, 0.03)
    variacao5 = random.uniform(-0.03, 0.03)

    montante_base = calcular_montante_composto(capital, aporte, taxa_base, meses)
    montante1 = montante_base * (1 + variacao1)
    montante2 = montante_base * (1 + variacao2)
    montante3 = montante_base * (1 + variacao3)
    montante4 = montante_base * (1 + variacao4)
    montante5 = montante_base * (1 + variacao5)

    valores = [montante1, montante2, montante3, montante4, montante5]

    media = statistics.mean(valores)
    mediana = statistics.median(valores)
    desvio = statistics.stdev(valores)

    return media, mediana, desvio, valores


def calcular_datas(meses):
    """Retorna data atual e data estimada de resgate."""
    data_atual = datetime.date.today()
    data_resgate = data_atual + datetime.timedelta(days=meses * 30)
    return data_atual, data_resgate


def gerar_barra(valor, maior_valor, largura=50):
    """Gera barra ASCII proporcional ao maior valor. Sem uso de laços."""
    blocos = round((valor / maior_valor) * largura)
    return '█' * blocos


def validar_entradas(capital, aporte, meses):
    """Valida se as entradas principais são positivas."""
    if capital <= 0:
        print("ERRO: O capital inicial deve ser positivo.")
        exit()
    if aporte < 0:
        print("ERRO: O aporte mensal não pode ser negativo.")
        exit()
    if meses <= 0:
        print("ERRO: O prazo deve ser positivo.")
        exit()


def gerar_relatorio(capital, aporte, meses, cdi_anual_pct,
                    percentual_cdb, percentual_lci,
                    rentabilidade_fii, meta):
    """Gera o relatório completo do PyInvest."""

    # Cálculos
    total_investido = calcular_total_investido(capital, aporte, meses)
    valor_cdb = calcular_cdb(capital, aporte, meses, cdi_anual_pct, percentual_cdb)
    valor_lci = calcular_lci(capital, aporte, meses, cdi_anual_pct, percentual_lci)
    valor_poupanca = calcular_poupanca(capital, aporte, meses)
    media_fii, mediana_fii, desvio_fii, _ = calcular_fii(capital, aporte, meses, rentabilidade_fii)
    data_atual, data_resgate = calcular_datas(meses)

    # Escala dinâmica dos gráficos
    maior_valor = max(valor_cdb, valor_lci, valor_poupanca, media_fii)
    barra_cdb = gerar_barra(valor_cdb, maior_valor)
    barra_lci = gerar_barra(valor_lci, maior_valor)
    barra_poupanca = gerar_barra(valor_poupanca, maior_valor)
    barra_fii = gerar_barra(media_fii, maior_valor)

    # Melhor opção 
    resultados = {
        'CDB': valor_cdb,
        'LCI/LCA': valor_lci,
        'Poupança': valor_poupanca,
        'FII (Média)': media_fii,
    }
    melhor_nome = max(resultados, key=resultados.get)
    melhor_valor = resultados[melhor_nome]

    # Meta
    meta_atingida = "Sim" if melhor_valor >= meta else "Não"

    # Relatório
    sep = '=' * 50
    lin = '-' * 50

    print(sep)
    print(f"RELATÓRIO PYINVEST - {data_atual.strftime('%d/%m/%Y')}")
    print(f"Data estimada de resgate: {data_resgate.strftime('%d/%m/%Y')}")
    print(f"Total investido: {formatar_moeda(total_investido)}")
    print(lin)

    print(f"{'CDB':<12}: {formatar_moeda(valor_cdb)}")
    print(f"{'Gráfico':<12}: {barra_cdb}")
    print(f"{'LCI/LCA':<12}: {formatar_moeda(valor_lci)}")
    print(f"{'Gráfico':<12}: {barra_lci}")
    print(f"{'Poupança':<12}: {formatar_moeda(valor_poupanca)}")
    print(f"{'Gráfico':<12}: {barra_poupanca}")
    print(f"{'FII (Média)':<12}: {formatar_moeda(media_fii)}")
    print(f"{'Gráfico':<12}: {barra_fii}")
    print(lin)

    print(f"Estatísticas FII (Mediana): {formatar_moeda(mediana_fii)}")
    print(f"Desvio Padrão FII: {formatar_moeda(desvio_fii)}")
    print(f"Meta atingida? {meta_atingida}")
    print()
    print(f"Melhor opção: {melhor_nome} com {formatar_moeda(melhor_valor)}")


# Programa principal

def main():
    print("==================== PYINVEST ====================")

    capital = float(input("Capital Inicial (R$): "))
    aporte = float(input("Aporte Mensal (R$): "))
    meses = int(input("Prazo (meses): "))
    cdi_anual = float(input("CDI Anual (%): "))
    perc_cdb = float(input("Percentual CDI no CDB (%): "))
    perc_lci = float(input("Percentual CDI na LCI (%): "))
    rent_fii = float(input("Rentabilidade FII (%): "))
    meta = float(input("Meta Financeira (R$): "))

    validar_entradas(capital, aporte, meses)

    print()
    gerar_relatorio(capital, aporte, meses, cdi_anual,
                    perc_cdb, perc_lci, rent_fii, meta)


main()
