import time

from flask import Flask, render_template, request, redirect, url_for
from agencia import Agencia
from relatorio import Relatorio, PERIODOS

app = Flask(__name__)


# filtro usado no HTML: 1234.5 vira "1.234,50" (padrão brasileiro)
@app.template_filter("moeda")
def formatar_moeda(valor):
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# Lê o JSON só uma vez, quando o servidor liga
banco = Agencia("0001", "", "")  # nome e endereço vêm do arquivo
banco.carregar()


def ler_valor(texto):
    texto = texto.strip().replace(",", ".")
    if texto.replace(".", "", 1).isdigit():
        return float(texto)
    return -1


# todas as rotas terminam aqui: volta para a página principal com a mensagem
def voltar(mensagem):
    return redirect(url_for("index", msg=mensagem))


@app.route("/")
def index():
    busca = request.args.get("busca", "").strip()
    msg = request.args.get("msg", "")

    if busca != "":
        clientes = banco.procurar_clientes(busca)
    else:
        clientes = banco.clientes_ordenados()

    return render_template("index.html", banco=banco, clientes=clientes,
                           contas=banco.contas_ordenadas(), mensagem=msg, busca=busca)


# ---------- clientes e contas ----------
@app.route("/cliente", methods=["POST"])
def novo_cliente():
    cpf = request.form["cpf"]
    msg = banco.cadastrar_cliente(request.form["nome"], cpf,
                                  request.form["telefone"], request.form["email"])
    if not msg.startswith("Erro"):
        msg = msg + " " + banco.abrir_conta(cpf, request.form["tipo"])
    return voltar(msg)


@app.route("/atualizar_cliente", methods=["POST"])
def atualizar_cliente():
    return voltar(banco.atualizar_cliente(request.form["cpf"], request.form["nome"],
                                          request.form["telefone"], request.form["email"]))


@app.route("/conta", methods=["POST"])
def nova_conta():
    return voltar(banco.abrir_conta(request.form["cpf"], request.form["tipo"]))


@app.route("/encerrar_conta", methods=["POST"])
def encerrar_conta():
    return voltar(banco.encerrar_conta(request.form["numero"]))


@app.route("/extrato", methods=["POST"])
def extrato():
    return voltar(banco.extrato(request.form["numero"]))


# ---------- operações ----------
@app.route("/deposito", methods=["POST"])
def deposito():
    valor = ler_valor(request.form["valor"])
    return voltar(banco.depositar(request.form["numero"], valor))


@app.route("/saque", methods=["POST"])
def saque():
    valor = ler_valor(request.form["valor"])
    return voltar(banco.sacar(request.form["numero"], valor))


@app.route("/transferencia", methods=["POST"])
def transferencia():
    valor = ler_valor(request.form["valor"])
    return voltar(banco.transferir(request.form["origem"], request.form["destino"], valor))


# ---------- conta corrente ----------
@app.route("/cadastrar_pix", methods=["POST"])
def cadastrar_pix():
    return voltar(banco.cadastrar_pix(request.form["numero"], request.form["chave"]))


@app.route("/transferir_pix", methods=["POST"])
def transferir_pix():
    valor = ler_valor(request.form["valor"])
    return voltar(banco.transferir_pix(request.form["origem"], request.form["chave"], valor))


@app.route("/tarifa", methods=["POST"])
def tarifa():
    return voltar(banco.cobrar_tarifas())


# ---------- poupança ----------
@app.route("/render", methods=["POST"])
def render():
    return voltar(banco.render_poupancas())


@app.route("/projecao", methods=["POST"])
def projecao():
    meses = request.form["meses"].strip()
    if not meses.isdigit():
        return voltar("Erro: número de meses inválido.")
    return voltar(banco.projecao(request.form["numero"], int(meses)))


@app.route("/resgatar", methods=["POST"])
def resgatar():
    return voltar(banco.resgatar(request.form["numero"]))


# ---------- Etapa 6: gráficos ----------
@app.route("/graficos")
def graficos():
    cpf = request.args.get("cpf", "").strip()
    periodo = request.args.get("periodo", "0")

    dias = 0
    if periodo.isdigit() and int(periodo) in PERIODOS:
        dias = int(periodo)

    arquivos = []
    if cpf == "":
        relatorio = Relatorio(banco.todas_contas(), banco.get_nome(), dias)
        arquivos = relatorio.gerar_graficos()
        texto = relatorio.get_texto_tendencia()
    else:
        cli = banco.buscar_cliente(cpf)
        if cli is None:
            texto = "Erro: cliente não encontrado."
        else:
            relatorio = Relatorio(cli.get_contas(), cli.get_nome(), dias)
            arquivos = relatorio.gerar_graficos()
            texto = relatorio.get_texto_tendencia()

    # número que muda a cada vez, para o navegador não mostrar a imagem antiga
    versao = int(time.time())
    return render_template("graficos.html", banco=banco, cpf=cpf, dias=dias, periodos=PERIODOS,
                           arquivos=arquivos, texto=texto, versao=versao)


if __name__ == "__main__":
    print("Acesse: http://127.0.0.1:5000  (aperte Ctrl+C para salvar e sair)")
    try:
        app.run(debug=False)
    finally:
        # Salva o JSON só uma vez, quando o servidor é fechado
        banco.salvar()
