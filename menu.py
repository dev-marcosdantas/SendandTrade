from agencia import Agencia


def ler_valor(texto):
    texto = input(texto).strip().replace(",", ".")
    if texto.replace(".", "", 1).isdigit():
        return float(texto)
    return -1


def escolher_tipo():
    op = input("Tipo de conta (1 - Corrente, 2 - Poupança): ").strip()
    if op == "2":
        return "Poupança"
    return "Corrente"


def exibir_menu():
    banco = Agencia("0001", "", "")  # nome e endereço vêm do arquivo
    banco.carregar()  # JSON lido só aqui

    opcao = ""
    while opcao != "0":
        print("\n" + "=" * 45)
        print("     SEND&TRADE - Agência", banco.get_numero(), "-", banco.get_nome())
        print("=" * 45)
        print(" 1 - Cadastrar cliente e abrir conta")
        print(" 2 - Abrir nova conta para cliente")
        print(" 3 - Atualizar cadastro")
        print(" 4 - Procurar cliente")
        print(" 5 - Consultar conta / extrato")
        print(" 6 - Depositar")
        print(" 7 - Sacar")
        print(" 8 - Transferir")
        print(" 9 - Encerrar conta")
        print("10 - Cadastrar chave Pix")
        print("11 - Transferir por Pix")
        print("12 - Cobrar tarifa mensal")
        print("13 - Render poupanças")
        print("14 - Projeção da poupança")
        print("15 - Resgate total da poupança")
        print("16 - Listar clientes")
        print("17 - Listar contas")
        print("18 - Relatório geral")
        print("19 - Visualizar todas as agências (banco todo)")
        print(" 0 - Sair e salvar")
        opcao = input("Opção: ").strip()

        if opcao == "1":
            nome = input("Nome: ")
            cpf = input("CPF: ")
            telefone = input("Telefone: ")
            email = input("Email: ")
            msg = banco.cadastrar_cliente(nome, cpf, telefone, email)
            print(msg)
            if not msg.startswith("Erro"):
                print(banco.abrir_conta(cpf, escolher_tipo()))

        elif opcao == "2":
            cpf = input("CPF do cliente: ")
            print(banco.abrir_conta(cpf, escolher_tipo()))

        elif opcao == "3":
            cpf = input("CPF do cliente: ")
            print("(deixe em branco o que não quiser mudar)")
            nome = input("Novo nome: ")
            telefone = input("Novo telefone: ")
            email = input("Novo email: ")
            print(banco.atualizar_cliente(cpf, nome, telefone, email))

        elif opcao == "4":
            termo = input("CPF ou nome: ")
            achados = banco.procurar_clientes(termo)
            if len(achados) == 0:
                print("Nenhum cliente encontrado.")
            for cli in achados:
                print(cli.descricao())
                for conta in cli.get_contas():
                    print("   -", conta.descricao())

        elif opcao == "5":
            print(banco.extrato(input("Número da conta: ")))

        elif opcao == "6":
            numero = input("Número da conta: ")
            valor = ler_valor("Valor: R$ ")
            print(banco.depositar(numero, valor))

        elif opcao == "7":
            numero = input("Número da conta: ")
            valor = ler_valor("Valor: R$ ")
            print(banco.sacar(numero, valor))

        elif opcao == "8":
            origem = input("Conta de origem: ")
            destino = input("Conta de destino: ")
            valor = ler_valor("Valor: R$ ")
            print(banco.transferir(origem, destino, valor))

        elif opcao == "9":
            print(banco.encerrar_conta(input("Número da conta: ")))

        elif opcao == "10":
            numero = input("Número da conta corrente: ")
            chave = input("Chave Pix (CPF, email, telefone...): ")
            print(banco.cadastrar_pix(numero, chave))

        elif opcao == "11":
            origem = input("Conta de origem: ")
            chave = input("Chave Pix do destino: ")
            valor = ler_valor("Valor: R$ ")
            print(banco.transferir_pix(origem, chave, valor))

        elif opcao == "12":
            print(banco.cobrar_tarifas())

        elif opcao == "13":
            print(banco.render_poupancas())

        elif opcao == "14":
            numero = input("Número da poupança: ")
            meses = input("Quantos meses? ").strip()
            if meses.isdigit():
                print(banco.projecao(numero, int(meses)))
            else:
                print("Erro: número de meses inválido.")

        elif opcao == "15":
            print(banco.resgatar(input("Número da poupança: ")))

        elif opcao == "16":
            for cli in banco.clientes_ordenados():
                print(cli.descricao())

        elif opcao == "17":
            for conta in banco.contas_ordenadas():
                print(conta.descricao())

        elif opcao == "18":
            print("Clientes:", len(banco.get_clientes()))
            print("Contas:", len(banco.todas_contas()))
            print(f"Saldo total: R$ {banco.montante_total():.2f}")
            print(f"Saldo médio: R$ {banco.saldo_medio():.2f}")
            print(f"Maior saldo: R$ {banco.maior_saldo():.2f}")
            print(f"Menor saldo: R$ {banco.menor_saldo():.2f}")

        elif opcao == "19":
            print("\n--- TODAS AS AGÊNCIAS DO BANCO ---")
            for ag in banco.listar_todas_agencias():
                print(f"Agência {ag['numero']} - {ag['nome']} | Endereço: {ag['endereco']} | Clientes: {len(ag['clientes'])}")

        elif opcao == "0":
            banco.salvar()  # JSON gravado só aqui
            print("Encerrando...")

        else:
            print("Opção inválida.")