from flask import Flask, render_template, request, redirect, url_for
from agencia import Agencia

app = Flask(__name__)


@app.template_filter("moeda")
def formatar_moeda(valor):
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


agencia_atual = "0001"
banco = Agencia(agencia_atual, "", "")
banco.carregar()


def ler_valor(texto):
    texto = texto.strip().replace(",", ".")
    if texto.replace(".", "", 1).isdigit():
        return float(texto)
    return -1


@app.route("/")
def index():
    busca = request.args.get("busca", "").strip()
    msg = request.args.get("msg", "")

    if banco.get_numero() == "TODAS":
        banco.carregar()

    if busca:
        clientes = banco.procurar_clientes(busca)
    else:
        clientes = banco.clientes_ordenados()

    contas = banco.contas_ordenadas()
    saldos = [c.get_saldo() for c in contas]

    resumo_geral = {
        "qtd_clientes": len(banco.get_clientes()),
        "qtd_contas": len(contas),
        "saldo_total": sum(saldos) if saldos else 0.0,
        "maior_saldo": max(saldos) if saldos else 0.0,
        "menor_saldo": min(saldos) if saldos else 0.0,
        "saldo_medio": (sum(saldos) / len(contas)) if contas else 0.0,
    }

    return render_template(
        "index.html",
        banco=banco,
        clientes=clientes,
        contas=contas,
        agencias=banco.listar_todas_agencias(),
        resumo_geral=resumo_geral,
        mensagem=msg,
        busca=busca
    )


@app.route("/trocar_agencia", methods=["POST"])
def trocar_agencia():
    global banco, agencia_atual
    nova_agencia = request.form.get("agencia", "0001")
    if agencia_atual != "TODAS":
        banco.salvar()
    agencia_atual = nova_agencia
    banco = Agencia(agencia_atual, "", "")
    banco.carregar()
    return redirect(url_for("index"))


@app.route("/cliente", methods=["POST"])
def novo_cliente():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    nome = request.form.get("nome", "")
    cpf = request.form.get("cpf", "")
    telefone = request.form.get("telefone", "")
    email = request.form.get("email", "")
    tipo = request.form.get("tipo", "Corrente")
    msg = banco.cadastrar_cliente(nome, cpf, telefone, email)
    if not msg.startswith("Erro"):
        msg = msg + " " + banco.abrir_conta(cpf, tipo)
    return redirect(url_for("index", msg=msg))


@app.route("/atualizar_cliente", methods=["POST"])
def atualizar_cliente():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    cpf = request.form.get("cpf", "")
    nome = request.form.get("nome", "")
    telefone = request.form.get("telefone", "")
    email = request.form.get("email", "")
    msg = banco.atualizar_cliente(cpf, nome, telefone, email)
    return redirect(url_for("index", msg=msg))


@app.route("/conta", methods=["POST"])
def nova_conta():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    cpf = request.form.get("cpf", "")
    tipo = request.form.get("tipo", "Corrente")
    msg = banco.abrir_conta(cpf, tipo)
    return redirect(url_for("index", msg=msg))


@app.route("/encerrar_conta", methods=["POST"])
def encerrar_conta():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    numero = request.form.get("numero", "")
    msg = banco.encerrar_conta(numero)
    return redirect(url_for("index", msg=msg))


@app.route("/deposito", methods=["POST"])
def deposito():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    numero = request.form.get("numero", "")
    valor = ler_valor(request.form.get("valor", ""))
    msg = banco.depositar(numero, valor)
    return redirect(url_for("index", msg=msg))


@app.route("/saque", methods=["POST"])
def saque():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    numero = request.form.get("numero", "")
    valor = ler_valor(request.form.get("valor", ""))
    msg = banco.sacar(numero, valor)
    return redirect(url_for("index", msg=msg))


@app.route("/transferencia", methods=["POST"])
def transferencia():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    origem = request.form.get("origem", "")
    destino = request.form.get("destino", "")
    valor = ler_valor(request.form.get("valor", ""))
    msg = banco.transferir(origem, destino, valor)
    return redirect(url_for("index", msg=msg))


@app.route("/cadastrar_pix", methods=["POST"])
def cadastrar_pix():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    numero = request.form.get("numero", "")
    chave = request.form.get("chave", "")
    msg = banco.cadastrar_pix(numero, chave)
    return redirect(url_for("index", msg=msg))


@app.route("/transferir_pix", methods=["POST"])
def transferir_pix():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    origem = request.form.get("origem", "")
    chave = request.form.get("chave", "")
    valor = ler_valor(request.form.get("valor", ""))
    msg = banco.transferir_pix(origem, chave, valor)
    return redirect(url_for("index", msg=msg))


@app.route("/tarifa", methods=["POST"])
def tarifa():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    msg = banco.cobrar_tarifas()
    return redirect(url_for("index", msg=msg))


@app.route("/render", methods=["POST"])
def render():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    msg = banco.render_poupancas()
    return redirect(url_for("index", msg=msg))


@app.route("/resgatar", methods=["POST"])
def resgatar():
    if banco.get_numero() == "TODAS":
        return redirect(url_for("index", msg="Selecione uma agência específica para operar."))
    numero = request.form.get("numero", "")
    msg = banco.resgatar(numero)
    return redirect(url_for("index", msg=msg))


if __name__ == "__main__":
    try:
        print("Acesse: http://127.0.0.1:5000  (aperte Ctrl+C para salvar e sair)")
        app.run(debug=False)
    finally:
        banco.salvar()