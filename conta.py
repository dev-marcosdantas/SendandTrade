from abc import ABC, abstractmethod
from datetime import date

# tipos de transação que tiram dinheiro da conta (os outros colocam)
SAIDAS = ["SAQUE", "PAGAMENTO", "PIX_ENVIADO", "TRANSFERENCIA_ENVIADA", "TARIFA"]


class Conta(ABC):
    # Classe abstrata: não dá para criar uma Conta, só Corrente ou Poupança.
    # Atributos com _ são protegidos (# no UML): as classes filhas podem usar.

    def __init__(self, numero, cliente, agencia, saldo=0.0):
        self._numero = str(numero)
        self._saldo = saldo
        self._agencia = agencia
        self._cliente = cliente  # cada conta tem apenas 1 cliente
        self._transacoes = []    # cada uma é {"tipo": ..., "valor": ..., "data": ...}

    def get_numero(self):
        return self._numero

    def get_saldo(self):
        return self._saldo

    def get_agencia(self):
        return self._agencia

    def get_cliente(self):
        return self._cliente

    def get_transacoes(self):
        return self._transacoes

    def registrar(self, tipo, valor, data=""):
        if data == "":
            data = date.today().isoformat()  # ex.: "2026-12-03"
        self._transacoes.append({"tipo": tipo, "valor": valor, "data": data})

    def depositar(self, valor, tipo="DEPOSITO"):
        if valor <= 0:
            return False
        self._saldo = self._saldo + valor
        self.registrar(tipo, valor)
        return True

    # cada tipo de conta saca de um jeito, então as filhas são obrigadas a escrever
    @abstractmethod
    def sacar(self, valor, tipo="SAQUE"):
        pass

    @abstractmethod
    def tipo(self):
        pass

    def descricao(self):
        return (f"Conta {self._numero} | {self.tipo()} | Titular: {self._cliente.get_nome()} "
                f"| Saldo: R$ {self._saldo:.2f}")


class ContaCorrente(Conta):
    def __init__(self, numero, cliente, agencia, saldo=0.0, limite=500.0, tarifa=10.0):
        super().__init__(numero, cliente, agencia, saldo)
        self.__limite_cheque_especial = limite
        self.__tarifa_mensal = tarifa
        self.__chaves_pix = []

    def get_limite(self):
        return self.__limite_cheque_especial

    def get_tarifa(self):
        return self.__tarifa_mensal

    def get_chaves_pix(self):
        return self.__chaves_pix

    def tipo(self):
        return "Corrente"

    def sacar(self, valor, tipo="SAQUE"):
        if valor <= 0:
            return False
        if valor > self._saldo + self.__limite_cheque_especial:
            return False
        self._saldo = self._saldo - valor
        self.registrar(tipo, valor)
        return True

    def cobrar_tarifa_mensal(self):
        # a tarifa é cobrada mesmo que o saldo fique negativo
        if self.__tarifa_mensal > 0:
            self._saldo = self._saldo - self.__tarifa_mensal
            self.registrar("TARIFA", self.__tarifa_mensal)

    def emitir_extrato(self):
        texto = f"Extrato da conta {self._numero} - {self._cliente.get_nome()}\n"
        if len(self._transacoes) == 0:
            texto = texto + "  Nenhuma movimentação.\n"
        for t in self._transacoes:
            sinal = "+"
            if t["tipo"] in SAIDAS:
                sinal = "-"
            texto = texto + f"  {t['data']}  {t['tipo']}  {sinal}R$ {t['valor']:.2f}\n"
        texto = texto + f"Saldo atual: R$ {self._saldo:.2f}"
        texto = texto + f" (cheque especial: R$ {self.__limite_cheque_especial:.2f})"
        return texto

    def cadastrar_chave_pix(self, chave):
        chave = chave.strip()
        if chave == "" or chave in self.__chaves_pix:
            return False
        self.__chaves_pix.append(chave)
        return True


class ContaPoupanca(Conta):
    def __init__(self, numero, cliente, agencia, saldo=0.0, taxa=0.005):
        super().__init__(numero, cliente, agencia, saldo)
        self.__taxa_rendimento = taxa  # 0,5% ao mês (no arquivo cada conta tem a sua)

    def get_taxa(self):
        return self.__taxa_rendimento

    def tipo(self):
        return "Poupança"

    def sacar(self, valor, tipo="SAQUE"):
        if valor <= 0:
            return False
        if valor > self._saldo:  # poupança não fica negativa
            return False
        self._saldo = self._saldo - valor
        self.registrar(tipo, valor)
        return True

    def aplicar_rendimento(self):
        rendimento = round(self._saldo * self.__taxa_rendimento, 2)
        if rendimento > 0:
            self._saldo = self._saldo + rendimento
            self.registrar("RENDIMENTO", rendimento)

    def consultar_projecao_rendimento(self, meses):
        # só calcula, não mexe no saldo
        valor = self._saldo
        for i in range(meses):
            valor = valor + valor * self.__taxa_rendimento
        return round(valor, 2)

    def resgate_total(self):
        valor = self._saldo
        if valor > 0:
            self.sacar(valor)
        return valor
