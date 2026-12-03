from flask import Flask, render_template, request, redirect
from agencia import Agencia

app = Flask(__name__)

# Lê o JSON só uma vez, quando o servidor liga
banco = Agencia("0001", "", "")  # nome e endereço vêm do arquivo
banco.carregar()

mensagem = ""  # última mensagem mostrada na página


def ler_valor(texto):
    texto = texto.strip().replace(",", ".")
    if texto.replace(".", "", 1).isdigit():
        return float(texto)
    return -1


@app.route("/")
def index():
    global mensagem
    msg = mensagem
    mensagem = ""

    busca = request.args.get("busca", "")
    if busca != "":
        clientes = banco.procurar_clientes(busca)
    else:
        clientes = banco.clientes_ordenados()

    return render_template("index.html", banco=banco, clientes=clientes,
                           contas=banco.contas_ordenadas(), mensagem=msg, busca=busca)


@app.route("/cliente", methods=["POST"])
def novo_cliente():
    global mensagem
    cpf = request.form["cpf"]
    mensagem = banco.cadastrar_cliente(request.form["nome"], cpf,
                                       request.form["telefone"], request.form["email"])
    if not mensagem.startswith("Erro"):
        mensagem = banco.abrir_conta(cpf, request.form["tipo"])
    return redirect("/")


@app.route("/atualizar", methods=["POST"])
def atualizar():
    global mensagem
    mensagem = banco.atualizar_cliente(request.form["cpf"], request.form["nome"],
                                       request.form["telefone"], request.form["email"])
    return redirect("/")


@app.route("/conta", methods=["POST"])
def nova_conta():
    global mensagem
    mensagem = banco.abrir_conta(request.form["cpf"], request.form["tipo"])
    return redirect("/")


@app.route("/encerrar", methods=["POST"])
def encerrar():
    global mensagem
    mensagem = banco.encerrar_conta(request.form["numero"])
    return redirect("/")


@app.route("/deposito", methods=["POST"])
def deposito():
    global mensagem
    valor = ler_valor(request.form["valor"])
    mensagem = banco.depositar(request.form["numero"], valor)
    return redirect("/")


@app.route("/saque", methods=["POST"])
def saque():
    global mensagem
    valor = ler_valor(request.form["valor"])
    mensagem = banco.sacar(request.form["numero"], valor)
    return redirect("/")


@app.route("/transferencia", methods=["POST"])
def transferencia():
    global mensagem
    valor = ler_valor(request.form["valor"])
    mensagem = banco.transferir(request.form["origem"], request.form["destino"], valor)
    return redirect("/")


@app.route("/pix", methods=["POST"])
def pix():
    global mensagem
    mensagem = banco.cadastrar_pix(request.form["numero"], request.form["chave"])
    return redirect("/")


@app.route("/transferir_pix", methods=["POST"])
def transferir_pix():
    global mensagem
    valor = ler_valor(request.form["valor"])
    mensagem = banco.transferir_pix(request.form["origem"], request.form["chave"], valor)
    return redirect("/")


@app.route("/tarifa", methods=["POST"])
def tarifa():
    global mensagem
    mensagem = banco.cobrar_tarifas()
    return redirect("/")


@app.route("/render", methods=["POST"])
def render():
    global mensagem
    mensagem = banco.render_poupancas()
    return redirect("/")


@app.route("/projecao", methods=["POST"])
def projecao():
    global mensagem
    meses = request.form["meses"].strip()
    if meses.isdigit():
        mensagem = banco.projecao(request.form["numero"], int(meses))
    else:
        mensagem = "Erro: número de meses inválido."
    return redirect("/")


@app.route("/resgate", methods=["POST"])
def resgate():
    global mensagem
    mensagem = banco.resgatar(request.form["numero"])
    return redirect("/")


@app.route("/extrato", methods=["POST"])
def extrato():
    global mensagem
    mensagem = banco.extrato(request.form["numero"])
    return redirect("/")


if __name__ == "__main__":
    print("Acesse: http://127.0.0.1:5000  (aperte Ctrl+C para salvar e sair)")
    try:
        app.run(debug=False)
    finally:
        # Salva o JSON só uma vez, quando o servidor é fechado
        banco.salvar()
