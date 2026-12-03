def limpar_cpf(texto):
    # tira espaços, pontos e traço: "123.456.789-09" vira "12345678909"
    return texto.strip().replace(".", "").replace("-", "")


def formatar_cpf(cpf):
    # "12345678909" vira "123.456.789-09" (é assim que está no arquivo do professor)
    return cpf[0:3] + "." + cpf[3:6] + "." + cpf[6:9] + "-" + cpf[9:11]


def validar_cpf(cpf):
    cpf = limpar_cpf(cpf)
    if len(cpf) != 11 or not cpf.isdigit():
        return None
    if cpf == cpf[0] * 11:  # 111.111.111-11, 000.000.000-00... não valem
        return None

    # primeiro dígito verificador (pesos de 10 até 2)
    soma = 0
    for i in range(9):
        soma = soma + int(cpf[i]) * (10 - i)
    digito = soma * 10 % 11
    if digito == 10:
        digito = 0
    if digito != int(cpf[9]):
        return None

    # segundo dígito verificador (pesos de 11 até 2)
    soma = 0
    for i in range(10):
        soma = soma + int(cpf[i]) * (11 - i)
    digito = soma * 10 % 11
    if digito == 10:
        digito = 0
    if digito != int(cpf[10]):
        return None

    return cpf


class Cliente:
    # atributos com __ são privados (- no UML), só acessados pelos get
    def __init__(self, nome, cpf, telefone="", email=""):
        self.__nome = nome
        self.__cpf = cpf
        self.__telefone = telefone
        self.__email = email
        self.__contas = []  # um cliente pode ter várias contas

    def get_nome(self):
        return self.__nome

    def get_cpf(self):
        return self.__cpf

    def get_telefone(self):
        return self.__telefone

    def get_email(self):
        return self.__email

    def get_contas(self):
        return self.__contas

    def atualizar_cadastro(self, nome="", telefone="", email=""):
        # só muda o que foi preenchido
        if nome.strip() != "":
            self.__nome = nome.strip()
        if telefone.strip() != "":
            self.__telefone = telefone.strip()
        if email.strip() != "":
            self.__email = email.strip()

    def adicionar_conta(self, conta):
        self.__contas.append(conta)

    def remover_conta(self, numero_conta):
        for conta in self.__contas:
            if conta.get_numero() == str(numero_conta):
                self.__contas.remove(conta)
                return True
        return False

    def saldo_total(self):
        total = 0
        for conta in self.__contas:
            total = total + conta.get_saldo()
        return total

    def descricao(self):
        return (f"Cliente: {self.__nome} | CPF: {self.__cpf} | Tel: {self.__telefone} "
                f"| Email: {self.__email} | Contas: {len(self.__contas)}")
