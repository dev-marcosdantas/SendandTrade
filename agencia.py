import json
import os
from functools import reduce

from cliente import Cliente, validar_cpf, limpar_cpf, formatar_cpf
from conta import ContaCorrente, ContaPoupanca

# o arquivo de dados fica sempre na pasta do projeto,
# não importa de qual pasta o programa foi aberto
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO = os.path.join(PASTA, "dados_bancarios.json")


class Agencia:
    def __init__(self, numero, nome, endereco=""):
        self.__numero = numero
        self.__nome = nome
        self.__endereco = endereco
        self.__clientes = []
        self.__proximo_numero = 10001  # base do número da próxima conta

    def get_numero(self):
        return self.__numero

    def get_nome(self):
        return self.__nome

    def get_endereco(self):
        return self.__endereco

    def get_clientes(self):
        return self.__clientes

    # ---------- clientes ----------
    def adicionar_cliente(self, cliente):
        if isinstance(cliente, str):
            cliente = Cliente("(sem nome)", limpar_cpf(cliente))
        self.__clientes.append(cliente)

    def cadastrar_cliente(self, nome, cpf, telefone="", email=""):
        cpf = validar_cpf(cpf)
        if cpf is None:
            return "Erro: CPF inválido."
        if self.buscar_cliente(cpf) is not None:
            return "Erro: CPF já cadastrado."
        if nome.strip() == "":
            return "Erro: nome vazio."
        if email.strip() != "" and "@" not in email:
            return "Erro: email inválido."
        self.adicionar_cliente(Cliente(nome.strip(), cpf, telefone.strip(), email.strip()))
        return "Cliente cadastrado com sucesso!"

    def buscar_cliente(self, cpf):
        cpf = limpar_cpf(cpf)
        for cli in self.__clientes:
            if cli.get_cpf() == cpf:
                return cli
        return None

    def procurar_clientes(self, termo):
        termo = termo.strip().lower()
        resultado = []
        for cli in self.__clientes:
            if termo in cli.get_nome().lower() or termo in cli.get_cpf().lower():
                resultado.append(cli)
            else:
                for c in cli.get_contas():
                    if termo in c.get_numero().lower():
                        resultado.append(cli)
                        break
        return resultado

    def atualizar_cliente(self, cpf, nome, telefone, email):
        cli = self.buscar_cliente(cpf)
        if cli is None:
            return "Erro: cliente não encontrado."
        if email.strip() != "" and "@" not in email:
            return "Erro: email inválido."
        cli.atualizar_cadastro(nome, telefone, email)
        return "Cadastro atualizado!"

    # ---------- contas ----------
    def todas_contas(self):
        contas = []
        for cli in self.__clientes:
            for conta in cli.get_contas():
                contas.append(conta)
        return contas

    def abrir_conta(self, cpf, tipo):
        cli = self.buscar_cliente(cpf)
        if cli is None:
            return "Erro: cliente não encontrado."

        numero = self.gerar_numero_conta()

        if tipo == "Poupança":
            conta = ContaPoupanca(numero, cli, self)
        else:
            conta = ContaCorrente(numero, cli, self)
        cli.adicionar_conta(conta)
        return f"Conta {conta.tipo()} nº {numero} aberta com sucesso!"

    def gerar_numero_conta(self):
        base = self.__proximo_numero
        self.__proximo_numero = self.__proximo_numero + 1
        return f"{base}-{base % 9}"

    def buscar_conta(self, numero):
        numero = str(numero).strip()
        for conta in self.todas_contas():
            if conta.get_numero() == numero:
                return conta
        return None

    def encerrar_conta(self, numero):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if round(conta.get_saldo(), 2) != 0:
            return "Erro: a conta só pode ser encerrada com saldo zero."
        conta.get_cliente().remover_conta(conta.get_numero())
        return f"Conta {conta.get_numero()} encerrada."

    def depositar(self, numero, valor):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if conta.depositar(valor):
            return "Depósito realizado!"
        return "Erro: valor inválido."

    def sacar(self, numero, valor):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if conta.sacar(valor):
            return "Saque realizado!"
        return "Erro: saldo insuficiente ou valor inválido."

    def transferir(self, origem, destino, valor, tipo_saida="TRANSFERENCIA_ENVIADA",
                   tipo_entrada="TRANSFERENCIA_RECEBIDA"):
        conta_origem = self.buscar_conta(origem)
        conta_destino = self.buscar_conta(destino)
        if conta_origem is None or conta_destino is None:
            return "Erro: conta não encontrada."
        if conta_origem == conta_destino:
            return "Erro: origem e destino iguais."
        if conta_origem.sacar(valor, tipo_saida):
            conta_destino.depositar(valor, tipo_entrada)
            return "Transferência realizada!"
        return "Erro: saldo insuficiente ou valor inválido."

    # ---------- pix e tarifa (só conta corrente) ----------
    def buscar_conta_pix(self, chave):
        for conta in self.todas_contas():
            if isinstance(conta, ContaCorrente) and chave.strip() in conta.get_chaves_pix():
                return conta
        return None

    def cadastrar_pix(self, numero, chave):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if not isinstance(conta, ContaCorrente):
            return "Erro: só conta corrente pode ter chave Pix."
        if self.buscar_conta_pix(chave) is not None:
            return "Erro: essa chave já está em uso."
        if conta.cadastrar_chave_pix(chave):
            return "Chave Pix cadastrada!"
        return "Erro: chave inválida."

    def transferir_pix(self, origem, chave, valor):
        destino = self.buscar_conta_pix(chave)
        if destino is None:
            return "Erro: chave Pix não encontrada."
        return self.transferir(origem, destino.get_numero(), valor, "PIX_ENVIADO", "PIX_RECEBIDO")

    def cobrar_tarifas(self):
        for conta in self.todas_contas():
            if isinstance(conta, ContaCorrente):
                conta.cobrar_tarifa_mensal()
        return "Tarifa mensal cobrada das contas correntes!"

    # ---------- poupança ----------
    def render_poupancas(self):
        for conta in self.todas_contas():
            if isinstance(conta, ContaPoupanca):
                conta.aplicar_rendimento()
        return "Rendimento aplicado nas poupanças!"

    def projecao(self, numero, meses):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if not isinstance(conta, ContaPoupanca):
            return "Erro: projeção só para poupança."
        valor = conta.consultar_projecao_rendimento(meses)
        return f"Em {meses} mês(es) a conta {numero} terá R$ {valor:.2f}"

    def resgatar(self, numero):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if not isinstance(conta, ContaPoupanca):
            return "Erro: resgate total só para poupança."
        valor = conta.resgate_total()
        if valor <= 0:
            return "Erro: a poupança já está zerada."
        return f"Resgate de R$ {valor:.2f} realizado!"

    def extrato(self, numero):
        conta = self.buscar_conta(numero)
        if conta is None:
            return "Erro: conta não encontrada."
        if isinstance(conta, ContaCorrente):
            return conta.emitir_extrato()
        return conta.descricao()

    # ---------- listagens (Etapa 4) ----------
    def clientes_ordenados(self):
        return sorted(self.__clientes, key=lambda c: c.get_nome().lower())

    def contas_ordenadas(self):
        return sorted(self.todas_contas(), key=lambda c: c.get_cliente().get_nome().lower())

    def contas_saldo_positivo(self):
        return list(filter(lambda c: c.get_saldo() > 0, self.todas_contas()))

    def montante_total(self):
        return reduce(lambda soma, c: soma + c.get_saldo(), self.todas_contas(), 0.0)

    def maior_saldo(self):
        contas = self.todas_contas()
        if len(contas) == 0:
            return 0.0
        return max(contas, key=lambda c: c.get_saldo()).get_saldo()

    def menor_saldo(self):
        contas = self.todas_contas()
        if len(contas) == 0:
            return 0.0
        return min(contas, key=lambda c: c.get_saldo()).get_saldo()

    def saldo_medio(self):
        contas = self.todas_contas()
        if len(contas) == 0:
            return 0.0
        return self.montante_total() / len(contas)

    # ---------- JSON (só ao abrir e ao fechar) ----------
    def salvar(self, arquivo=ARQUIVO):
        if self.__numero == "TODAS":
            return
        with open(arquivo, "r", encoding="utf-8") as f:
            agencias = json.load(f)
        lista_clientes = []
        for cli in self.__clientes:
            lista_contas = []
            for conta in cli.get_contas():
                if isinstance(conta, ContaCorrente):
                    tipo = "ContaCorrente"
                else:
                    tipo = "ContaPoupanca"
                dados_conta = {
                    "tipo": tipo,
                    "numero": conta.get_numero(),
                    "saldo": round(conta.get_saldo(), 2),
                    "agencia": self.__numero
                }
                if isinstance(conta, ContaCorrente):
                    dados_conta["limiteChequeEspecial"] = conta.get_limite()
                    dados_conta["tarifaMensal"] = conta.get_tarifa()
                    dados_conta["chavesPix"] = conta.get_chaves_pix()
                else:
                    dados_conta["taxaRendimento"] = conta.get_taxa()
                dados_conta["transacoes"] = conta.get_transacoes()
                lista_contas.append(dados_conta)

            lista_clientes.append({
                "nome": cli.get_nome(),
                "cpf": formatar_cpf(cli.get_cpf()),
                "telefone": cli.get_telefone(),
                "email": cli.get_email(),
                "contas": lista_contas
            })

        minha_agencia = {
            "numero": self.__numero,
            "nome": self.__nome,
            "endereco": self.__endereco,
            "clientes": lista_clientes
        }

        achou = False
        for i in range(len(agencias)):
            if agencias[i]["numero"] == self.__numero:
                agencias[i] = minha_agencia
                achou = True
        if not achou:
            agencias.append(minha_agencia)

        with open(arquivo, "w", encoding="utf-8") as arq:
            json.dump(agencias, arq, ensure_ascii=False, indent=2)
        print("Dados salvos em", arquivo)

    def carregar(self, arquivo=ARQUIVO):
        self.__clientes = []
        with open(arquivo, "r", encoding="utf-8") as f:
            agencias = json.load(f)
        if len(agencias) == 0:
            print("Arquivo não encontrado. Começando do zero.")
            return

        for ag in agencias:
            for c in ag["clientes"]:
                for ct in c["contas"]:
                    base = int(ct["numero"].split("-")[0])
                    if base >= self.__proximo_numero:
                        self.__proximo_numero = base + 1

        # Se for "TODAS", carrega os clientes e contas de TODAS as agências juntas
        if self.__numero == "TODAS":
            self.__nome = "Todas as Agências (Banco Todo)"
            self.__endereco = "Rede Nacional"
            for ag in agencias:
                for c in ag["clientes"]:
                    cli = Cliente(c["nome"], limpar_cpf(c["cpf"]), c["telefone"], c["email"])
                    self.adicionar_cliente(cli)
                    for ct in c["contas"]:
                        if ct["tipo"] == "ContaPoupanca":
                            conta = ContaPoupanca(ct["numero"], cli, self, ct["saldo"], ct["taxaRendimento"])
                        else:
                            conta = ContaCorrente(ct["numero"], cli, self, ct["saldo"], ct["limiteChequeEspecial"], ct["tarifaMensal"])
                            for chave in ct["chavesPix"]:
                                conta.cadastrar_chave_pix(chave)
                        for t in ct["transacoes"]:
                            conta.registrar(t["tipo"], t["valor"], t["data"])
                        cli.adicionar_conta(conta)
            print("Todas as agências carregadas de", arquivo)
            return

        for ag in agencias:
            if ag["numero"] == self.__numero:
                self.__nome = ag["nome"]
                self.__endereco = ag["endereco"]

                for c in ag["clientes"]:
                    cli = Cliente(c["nome"], limpar_cpf(c["cpf"]), c["telefone"], c["email"])
                    self.adicionar_cliente(cli)

                    for ct in c["contas"]:
                        if ct["tipo"] == "ContaPoupanca":
                            conta = ContaPoupanca(ct["numero"], cli, self, ct["saldo"],
                                                  ct["taxaRendimento"])
                        else:
                            conta = ContaCorrente(ct["numero"], cli, self, ct["saldo"],
                                                  ct["limiteChequeEspecial"], ct["tarifaMensal"])
                            for chave in ct["chavesPix"]:
                                conta.cadastrar_chave_pix(chave)

                        for t in ct["transacoes"]:
                            conta.registrar(t["tipo"], t["valor"], t["data"])
                        cli.adicionar_conta(conta)

                print("Agência", self.__numero, "carregada de", arquivo)
                return

        print("Agência", self.__numero, "não está no arquivo. Começando do zero.")

    def listar_todas_agencias(self, arquivo=ARQUIVO):
        with open(arquivo, "r", encoding="utf-8") as f:
            return json.load(f)