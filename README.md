# Banco-PA / Send&Trade
Projeto de simulação de operações bancárias em Python desenvolvido para a disciplina de Programação A (PAC) na Universidade Federal de Sergipe (UFS).

---

### Registro de Desenvolvimento (Etapa 5 - Classes e UML)

O código foi refeito seguindo o diagrama UML da etapa:

- **Agencia** (`agencia.py`): número, nome, endereço e a lista de clientes. Só existe 1 agência, criada quando o programa abre.
- **Cliente** (`cliente.py`): nome, CPF, telefone, email e a lista de contas. Dá para atualizar o cadastro, adicionar e remover conta.
- **Conta** (`conta.py`) é **abstrata**: tem número, saldo, agência e o titular. O `sacar` é abstrato, então cada filha faz o seu.
  - **ContaCorrente**: cheque especial, tarifa mensal, extrato e chaves Pix. Cada conta tem o seu limite e a sua tarifa (as contas novas recebem R$ 500 e R$ 10).
  - **ContaPoupanca**: não fica negativa, rende pela taxa da conta (0,5% ao mês nas novas), tem projeção de rendimento e resgate total.
- **1 conta tem 1 cliente** e **1 cliente pode ter várias contas**. Não existe mais conta conjunta.
- **Encapsulamento**: atributos privados (`-` no UML) com `__` e protegidos (`#` no UML) com `_`. O acesso é feito pelos métodos `get_...`.
- **Correções**:
  - CPF agora é validado com os dígitos verificadores.
  - A busca encontra o cliente mesmo digitando o CPF com ponto e traço.
  - O arquivo de dados é lido e salvo sempre na pasta do projeto, de qualquer lugar que o programa seja aberto.
  - Conta encerrada não tem o número reaproveitado.
  - O site roda com `debug=False`.
- **Site com HTML + CSS + Python (Flask)**: agora tem todas as operações do terminal (antes era só visualização).
- **Dados (`dados_bancarios.json`, enviado pelo professor)**: lido só quando o programa abre e salvo só quando fecha (opção 0 no terminal ou Ctrl+C no site).
  - O arquivo tem 15 agências. Como o sistema usa apenas 1, o programa carrega só a agência **0001 (Agência Centro)**. Ao salvar, troca só ela no arquivo e mantém as outras 14 como estavam.
  - O formato do arquivo é mantido: CPF com ponto e traço, número da conta como `10020-3` (o dígito depois do traço é o resto da divisão por 9), e cada conta tem o próprio limite, tarifa ou taxa.
  - As movimentações ficam na lista `transacoes` (tipo, valor e data), como no arquivo.
  - **Atenção**: não rode o terminal e o site ao mesmo tempo, porque o último a fechar sobrescreve o que o outro salvou. E feche sempre pelo 0 ou Ctrl+C, senão as alterações se perdem.

---

### Registro de Desenvolvimento (23/10/2026)
**Desenvolvido por: Marcos Antônio Brito Dantas**

#### 1. Resumo das Modificações e Implementações (Etapa 4):
- **Ajustes na Arquitetura para Suporte Híbrido (Terminal + Web)**: Refatoração dos módulos `conta.py` e `menu.py` para corrigir inconsistências de compatibilidade, garantindo que o sistema funcione de forma integrada tanto via terminal quanto na interface web sem quebras ou conflitos com o arquivo de persistência `banco.json`.
- **Implementação de Funções de Alta Ordem e Programação Funcional**:
  - `listar_contas_saldo_positivo()`: Filtra contas ativas com saldo maior que zero utilizando `filter()` e expressões `lambda`.
  - `montante_total_banco()`: Recalcula e consolida o saldo total custodiado pelo banco utilizando `reduce()`.
  - `busca_maior_saldo()` e `busca_menor_saldo()`: Identificam os valores extremos de saldo do banco via `max()` e `min()`.
  - `obter_dados_dashboard()`: Método estruturado que consolida métricas para alimentar a interface do Dashboard.
- **Refatoração de Ordenações**: Atualização das funções de ordenação de contas, clientes e agências utilizando `sorted()` e chaves `lambda` em substituição a laços manuais.
- **Criação da Interface Web (Dashboard)**:
  - Desenvolvimento da interface visual utilizando Flask (`app.py`), HTML5 (`templates/index.html`) e CSS3 (`static/style.css`) com o auxílio de ferramentas de IA para a estruturação do layout responsivo.
  - Nesta etapa a interface web operava em modo **somente leitura (visualização)** para exibição das métricas financeiras (total de clientes, contas, saldo total, saldo médio, maior/menor saldo e listagens). Na Etapa 5 o site passou a fazer também as operações.

---

### Como Rodar o Projeto (Instruções para a Equipe)

O projeto pode ser executado em dois modos: **Modo Terminal** ou **Modo Web (Dashboard)**.

#### Pré-requisito Único
Certifique-se de ter o Python instalado na sua máquina. Para rodar a interface Web, instale o Flask executando no terminal:
`pip install flask`

#### 1. Executando o Modo Terminal (Menu Tradicional)
Se quiser rodar o menu interativo via terminal de texto:
1. Abra o terminal na pasta do projeto.
2. Execute o comando: `python main.py`

#### 2. Executando o Modo Web (Navegador)
Para usar o sistema pelo navegador:
1. Abra o terminal na pasta do projeto.
2. Execute o servidor Web: `python app.py`
3. O terminal exibirá o endereço local onde a aplicação está rodando.
4. Abra o seu navegador (Chrome, Edge ou Firefox) e acesse o endereço: `http://127.0.0.1:5000`
5. Para sair, aperte Ctrl+C no terminal (é aí que os dados são salvos).

#### 3. Rodando os testes
Na pasta do projeto:
```
python testes/teste_cliente.py
python testes/teste_conta.py
python testes/teste_json.py
```

---

### Registro de Desenvolvimento (21/10/2026)
**Desenvolvido por: Mateus Macedo Gonzaga**

- **Implementação de funções da etapa 4**: listar clientes e agências, calcular saldo total do banco, encontrar maior saldo

---

### Registro de Desenvolvimento (25/09/2026)
**Desenvolvido por: Mell Mass Ribeiro Melo**

Refatoração do sistema (25/09/2026):
- **Listas paralelas**: classes e dicionários substituídos por listas em `agencia.py`, `cliente.py` e `conta.py`, ligadas pela mesma posição.
- **Co-titulares**: vínculo entre contas e clientes guardado nas listas `tit_contas` e `tit_cpfs`.
- **Ordenação por nome**: listagens de agências, clientes e contas ordenadas com o método bolha.
- **Novo formato do `banco.json`**: dados salvos como listas, sem dicionários.

---

### Registro de Desenvolvimento (16/09/2026)
**Desenvolvido por: Mell Mass Ribeiro Melo**

Novas funcionalidades e persistência implementadas (16/09/2026):
- **Persistência de Dados em JSON (`salvar_json` e `carregar_json`)**: Implementado o salvamento automático e manual do estado do sistema (agências, clientes, contas e saldos) em arquivo `banco.json`, garantindo a manutenção dos dados entre execuções.
- **Relatório Geral do Banco (`gerar_relatorio_banco`)**: Criada funcionalidade para consolidação de métricas globais do banco, exibindo o total de agências, clientes, contas abertas e o saldo geral custodiado.
- **Listagens do Sistema (`listar_agencias`, `listar_clientes`, `listar_contas`)**: Adicionados métodos de consulta para exibição estruturada e individual de todas as agências, clientes e contas cadastradas.
- **Atualização da Interface (`exibir_menu`)**: Expandido o menu interativo em `menu.py` para comportar as novas opções de relatório, listagem e salvamento dos dados em JSON.
- **Configuração do Git (`.gitignore`)**: Criado o arquivo de filtro para ignorar arquivos temporários do Python, configurações de IDEs e o arquivo de persistência local (`banco.json`).

---

### Registro de Desenvolvimento (15/09/2026)
**Desenvolvido por: Marcos Antônio Brito Dantas**

Novas funcionalidades e refatorações implementadas (15/09/2026):
- **Criação da Classe Agência (`agencia.py`)**: Implementado o suporte a múltiplas agências com operações para cadastrar, procurar (por código ou nome) e apagar agência.
- **Suporte a Múltiplos Titulares**: Refatorada a classe `Conta` (`conta.py`) para permitir a inclusão de mais de um cliente (co-titular) na mesma conta bancária.
- **Busca de Clientes**: Adicionada a funcionalidade para buscar clientes por CPF ou nome, listando todas as contas e agências vinculadas ao cliente.
- **Classe de Interface/Menu (`menu.py`)**: Desvinculado o menu do arquivo principal, criando uma classe própria para gerenciar a interface com o usuário e a lógica do sistema.
- **Refatoração do Arquivo Principal (`main.py`)**: Simplificado o ponto de entrada da aplicação, inicializando apenas a classe `MenuInterface`.

---

### Registro de Desenvolvimento (02/09/2026)
**Desenvolvido por: Marcos Antônio Brito Dantas**

Funcionalidades implementadas (02/09/2026):
- Cadastro de cliente com criação automática da conta
- Abertura de conta adicional para cliente já cadastrado
- Consulta de saldo
- Operação de depósito com validações de valor
- Operação de saque com verificação de saldo disponível
- Estruturação e modularização dos arquivos (`cliente.py`, `conta.py` e `main.py`)
