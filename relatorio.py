import os
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")  # desenha o gráfico sem abrir janela (precisa disso no Flask)
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter

# A regressão linear usa o statsmodels, como no exemplo do professor.
# Se ele não estiver instalado, a mesma conta é feita "na mão" (mínimos quadrados).
try:
    import statsmodels.api as sm
    TEM_STATSMODELS = True
except ImportError:
    TEM_STATSMODELS = False

# os gráficos são salvos como imagem dentro de static/graficos
PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_GRAFICOS = os.path.join(PASTA, "static", "graficos")

PERIODOS = [0, 30, 90, 180, 365]  # em dias (0 = histórico completo)


class Relatorio:
    # Junta os gráficos de um grupo de contas:
    # as contas de um cliente ou todas as contas da agência.

    def __init__(self, contas, titulo, dias=0):
        self.__contas = contas
        self.__titulo = titulo      # nome do cliente ou da agência
        self.__dias = dias          # período: últimos N dias (0 = tudo)
        self.__texto_tendencia = "Tendência: não calculada."

    def get_texto_tendencia(self):
        return self.__texto_tendencia

    # ---------- período ----------
    def data_inicial(self):
        if self.__dias == 0:
            return ""  # "" vem antes de qualquer data, então entra tudo
        inicio = date.today() - timedelta(days=self.__dias)
        return inicio.isoformat()  # ex.: "2026-09-09"

    def transacoes_do_periodo(self):
        # as datas são texto "ano-mês-dia", então dá para comparar com >=
        inicio = self.data_inicial()
        lista = []
        for conta in self.__contas:
            for t in conta.get_transacoes():
                if t.get_data() >= inicio:
                    lista.append(t)
        return lista

    # ---------- 1. gráfico de pizza ----------
    def grafico_pizza(self):
        nomes = []
        valores = []
        if len(self.__contas) <= 10:
            # cliente: uma fatia para cada conta
            for conta in self.__contas:
                if conta.get_saldo() > 0:  # pizza não mostra valor negativo
                    nomes.append(conta.tipo() + " " + conta.get_numero())
                    valores.append(conta.get_saldo())
        else:
            # agência inteira: muitas contas, então junta por tipo
            total_corrente = 0
            total_poupanca = 0
            for conta in self.__contas:
                if conta.get_saldo() > 0:
                    if conta.tipo() == "Corrente":
                        total_corrente = total_corrente + conta.get_saldo()
                    else:
                        total_poupanca = total_poupanca + conta.get_saldo()
            if total_corrente > 0:
                nomes.append("Contas Correntes")
                valores.append(total_corrente)
            if total_poupanca > 0:
                nomes.append("Poupanças")
                valores.append(total_poupanca)

        if len(valores) == 0:
            return None  # sem saldo positivo não tem o que dividir

        fig, eixo = plt.subplots(figsize=(6, 5))
        eixo.pie(valores, labels=nomes, autopct="%1.1f%%", colors=["#2f855a", "#2b6cb0", "#d69e2e", "#805ad5"])
        eixo.set_title("Distribuição do patrimônio (saldo atual) - " + self.__titulo)
        return fig

    # ---------- 2. gráfico de barras ----------
    def totais_por_mes(self):
        entradas = {}  # ex.: {"2026-09": 1500.0}
        saidas = {}
        for t in self.transacoes_do_periodo():
            mes = t.get_data()[0:7]  # "2026-09-04" vira "2026-09"
            if mes not in entradas:
                entradas[mes] = 0
                saidas[mes] = 0
            if t.eh_saida():
                saidas[mes] = saidas[mes] + t.get_valor()
            else:
                entradas[mes] = entradas[mes] + t.get_valor()

        meses = sorted(entradas)
        lista_entradas = []
        lista_saidas = []
        for m in meses:
            lista_entradas.append(entradas[m])
            lista_saidas.append(saidas[m])
        return meses, lista_entradas, lista_saidas

    def grafico_barras(self):
        meses, entradas, saidas = self.totais_por_mes()
        if len(meses) == 0:
            return None

        posicoes = range(len(meses))
        rotulos = []
        for m in meses:
            rotulos.append(m[5:7] + "/" + m[0:4])  # "2026-09" vira "09/2026"

        fig, eixo = plt.subplots(figsize=(10, 4))
        # as barras ficam lado a lado: entradas um pouco à esquerda, saídas à direita
        eixo.bar([p - 0.2 for p in posicoes], entradas, width=0.4, label="Entradas", color="#2f855a")
        eixo.bar([p + 0.2 for p in posicoes], saidas, width=0.4, label="Saídas", color="#c53030")
        eixo.set_xticks(list(posicoes))
        eixo.set_xticklabels(rotulos, rotation=45)
        eixo.set_ylabel("R$")
        eixo.ticklabel_format(axis="y", style="plain")
        eixo.set_title("Movimentação por mês - " + self.__titulo)
        eixo.legend()
        fig.tight_layout()
        return fig

    # ---------- 3. gráfico de linhas ----------
    def historico_saldo(self):
        # junta as transações de todas as contas, em ordem de data
        todas = []
        saldo = 0
        for conta in self.__contas:
            saldo = saldo + conta.get_saldo()
            for t in conta.get_transacoes():
                todas.append(t)
        todas = sorted(todas, key=lambda t: t.get_data())

        # volta no tempo: desfaz cada transação para achar o saldo do começo
        for t in todas:
            saldo = saldo - t.valor_com_sinal()

        # refaz o caminho guardando o saldo no fim de cada dia
        inicio = self.data_inicial()
        datas = []
        saldos = []
        for t in todas:
            saldo = saldo + t.valor_com_sinal()
            if t.get_data() >= inicio:
                if len(datas) > 0 and datas[-1] == t.get_data():
                    saldos[-1] = round(saldo, 2)  # mesmo dia: só atualiza
                else:
                    datas.append(t.get_data())
                    saldos.append(round(saldo, 2))
        return datas, saldos

    def calcular_tendencia(self, datas, saldos):
        # regressão linear: saldo = a * dias + b  (a = quanto muda por dia)
        if len(datas) < 2:
            return None

        primeiro = date.fromisoformat(datas[0])
        x = []  # quantos dias se passaram desde a primeira data
        for d in datas:
            x.append((date.fromisoformat(d) - primeiro).days)

        if TEM_STATSMODELS:
            modelo = sm.OLS(saldos, sm.add_constant(x)).fit()
            b = modelo.params[0]
            a = modelo.params[1]
        else:
            # mínimos quadrados: a = soma((x - média x)(y - média y)) / soma((x - média x)²)
            media_x = sum(x) / len(x)
            media_y = sum(saldos) / len(saldos)
            cima = 0
            baixo = 0
            for i in range(len(x)):
                cima = cima + (x[i] - media_x) * (saldos[i] - media_y)
                baixo = baixo + (x[i] - media_x) ** 2
            a = cima / baixo
            b = media_y - a * media_x

        reta = []
        for xi in x:
            reta.append(a * xi + b)
        return a, reta

    def grafico_linhas(self):
        datas, saldos = self.historico_saldo()
        if len(datas) == 0:
            self.__texto_tendencia = "Tendência: nenhuma movimentação no período."
            return None

        dias_no_eixo = []
        for d in datas:
            dias_no_eixo.append(date.fromisoformat(d))  # texto vira data de verdade

        fig, eixo = plt.subplots(figsize=(10, 4))
        eixo.plot(dias_no_eixo, saldos, marker="o", markersize=3, color="#2b6cb0", label="Saldo")

        tendencia = self.calcular_tendencia(datas, saldos)
        if tendencia is None:
            self.__texto_tendencia = "Tendência: precisa de movimentação em pelo menos 2 dias diferentes."
        else:
            a, reta = tendencia
            eixo.plot(dias_no_eixo, reta, "--", color="#c53030", label="Regressão linear")
            if a > 0:
                self.__texto_tendencia = (f"Tendência POSITIVA: o saldo sobe em média R$ {a:.2f} por dia "
                                          f"(cerca de R$ {a * 30:.2f} por mês).")
            else:
                self.__texto_tendencia = (f"Tendência NEGATIVA: o saldo cai em média R$ {-a:.2f} por dia "
                                          f"(cerca de R$ {-a * 30:.2f} por mês).")

        eixo.set_ylabel("R$")
        eixo.ticklabel_format(axis="y", style="plain")
        eixo.set_title("Evolução do saldo - " + self.__titulo)
        eixo.legend()
        eixo.xaxis.set_major_formatter(DateFormatter("%d/%m/%Y"))  # data no padrão brasileiro
        fig.autofmt_xdate()  # deixa as datas inclinadas para não encavalar
        fig.tight_layout()
        return fig

    # ---------- gera e salva os 3 ----------
    def gerar_graficos(self):
        os.makedirs(PASTA_GRAFICOS, exist_ok=True)
        graficos = [
            ("pizza", self.grafico_pizza()),
            ("barras", self.grafico_barras()),
            ("linhas", self.grafico_linhas()),
        ]
        arquivos = []
        for nome, fig in graficos:
            caminho = os.path.join(PASTA_GRAFICOS, nome + ".png")
            if fig is not None:
                fig.savefig(caminho)
                plt.close(fig)  # libera a memória
                arquivos.append(nome + ".png")
            elif os.path.exists(caminho):
                os.remove(caminho)  # apaga o gráfico antigo para não mostrar errado
        return arquivos
