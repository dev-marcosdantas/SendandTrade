from datetime import date

# tipos de transação que tiram dinheiro da conta (os outros colocam)
SAIDAS = ["SAQUE", "PAGAMENTO", "PIX_ENVIADO", "TRANSFERENCIA_ENVIADA", "TARIFA"]


class Transacao:
    def __init__(self, tipo, valor, data=""):
        if data == "":
            data = date.today().isoformat()  # ex.: "2026-12-03"
        self.__tipo = tipo
        self.__valor = valor
        self.__data = data

    def get_tipo(self):
        return self.__tipo

    def get_valor(self):
        return self.__valor

    def get_data(self):
        return self.__data

    def eh_saida(self):
        return self.__tipo in SAIDAS

    # negativo se saiu dinheiro, positivo se entrou
    def valor_com_sinal(self):
        if self.eh_saida():
            return -self.__valor
        return self.__valor

    # o json não grava objeto, então vira dicionário na hora de salvar
    def para_dict(self):
        return {"tipo": self.__tipo, "valor": self.__valor, "data": self.__data}
