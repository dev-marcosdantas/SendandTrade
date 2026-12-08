# Banco-PA / Send&Trade
Projeto de simulação de operações bancárias em Python desenvolvido para a disciplina de Programação A (PAC) na Universidade Federal de Sergipe (UFS).



### Como rodar no VS Code

1. Abra a pasta do projeto no VS Code (**Arquivo → Abrir Pasta**). Na barra lateral, o `main.py`, o `app.py` e o `dados_bancarios.json` precisam aparecer juntos.
2. Abra o terminal (**Terminal → Novo Terminal**) e crie o ambiente virtual (só na primeira vez):
   - Windows: `python -m venv .venv` e depois `.venv\Scripts\activate`
   - Linux/macOS: `python3 -m venv .venv` e depois `source .venv/bin/activate`
3. Instale as bibliotecas (só na primeira vez): `pip install -r requirements.txt`
   - Opcional: `pip install statsmodels` (regressão linear igual ao exemplo do professor). Sem ele, o programa faz a mesma conta sozinho.
4. Para usar:
   - Terminal: `python main.py` (saia pela **opção 0** para salvar).
   - Site: `python app.py` e abra `http://127.0.0.1:5000` (saia com **Ctrl+C** no terminal para salvar).
   - Testes: `python testes/teste_cliente.py`, `python testes/teste_conta.py`, `python testes/teste_json.py` e `python testes/teste_relatorio.py`.

Atenção: os dados só são salvos ao fechar o programa (opção 0 ou Ctrl+C). Não rode o terminal e o site ao mesmo tempo.

---

### Registro de Desenvolvimento (08/12/2026) - Etapa 6
**Desenvolvido por: Mell Mass Ribeiro Melo**

#### O que foi feito na Etapa 6 (Transações, JSON, Gráficos e Tendência):
- **Classe `Transacao`** (`transacao.py`): criei a classe com tipo, valor e data. Agora cada conta guarda uma lista de objetos `Transacao` em vez de dicionários. A classe também diz se a transação é de saída (`eh_saida`) e vira dicionário na hora de salvar (`para_dict`).
- **Carregar e salvar em JSON**: mantive o formato do `dados_bancarios.json` do professor (Agência → Clientes → Contas → Transações). O arquivo continua sendo lido só quando o programa abre e salvo só quando ele fecha.
- **Classe `Relatorio`** (`relatorio.py`): coloquei os três gráficos pedidos dentro dela, usando o matplotlib:
  - pizza, mostrando como o saldo do cliente se divide entre as contas dele (na agência toda, entre corrente e poupança);
  - barras, com as entradas e as saídas de cada mês;
  - linhas, com a evolução do saldo ao longo do tempo.
  Dá para ver o histórico completo ou só os últimos 30, 90, 180 ou 365 dias.
- **Regressão linear (extra)**: no gráfico de linhas aparece a reta de tendência, e o programa escreve se a tendência é positiva ou negativa e quanto o saldo sobe ou cai por dia. Usei o `statsmodels` como no exemplo do professor; se ele não estiver instalado, o programa faz a mesma conta pela fórmula dos mínimos quadrados.
- **Onde ver**: no site, pela página `/graficos` (digita o CPF do cliente ou deixa vazio para a agência toda). No terminal, pela opção 20, que salva as imagens em `static/graficos`.
- **Correções**:
  - Voltei para o site os formulários de extrato, Pix, tarifa, projeção, resgate, encerrar conta e atualizar cadastro, que tinham sumido.
  - Tirei a troca de agência pelo site, porque ela salvava e lia o JSON no meio do programa, e a regra é usar o arquivo só ao abrir e ao fechar. A lista das agências do arquivo continua aparecendo na página e na opção 19.
  - A busca voltou a achar o cliente pelo CPF com ponto e traço, e agora também acha pelo número da conta.
  - Refiz os testes: agora são 4 arquivos e 10 testes, incluindo `Transacao`, JSON e `Relatorio`.
  - Voltei o `dados_bancarios.json` para o original, porque estava com movimentações de teste.

---

### Registro de Desenvolvimento (08/12/2026)
**Desenvolvido por: Marcos Antônio Brito Dantas**

#### Modificações de Hoje (Operações, Validação de Contas, Formatação e Compatibilidade Web - Etapa 5):
- **Correção das Operações Bancárias**: Corrigi as falhas que impediam operações como depósitos, saques, transferências entre contas e aplicação de rendimento nas poupanças, ajustando a integração entre os formulários/rotas da interface web (`app.py` e `templates/index.html`) e os métodos/operações das classes e módulos de conta e agência (`conta.py` e `agencia.py`) para que as ações sejam executadas corretamente e atualizem os saldos e transações.
- **Ajuste na Verificação de Contas e Titulares**: Corrigi os problemas na verificação e validação de contas e titulares durante consultas e operações, substituindo acessos diretos inconsistentes ou chaves/atributos antigos pelo uso dos getters e métodos das classes da Etapa 5 (`get_numero()`, `get_nome()`, `get_cpf()`, `get_contas()`, `get_cliente()`, `get_saldo()` e `tipo()`) nos trechos de exibição, busca e listagem em `templates/index.html` e na lógica de consulta das contas/titulares.
- **Numeração de Conta em Formato de Texto**: Alterei a leitura, validação e tratamento do número da conta para aceitar texto/string em vez de apenas número inteiro puro, modificando os pontos de entrada e conferência do número da conta (nos formulários/rotas em `app.py` e `templates/index.html` e nas verificações de número de conta) para suportar a numeração no formato definido pelo professor (como `10020-3`).
- **Padronização de Formatação no Padrão Brasileiro**: Ajustei a formatação de datas (`08/12/2026`), valores monetários (`R$`) e percentuais com vírgula (`0,5%`), além da organização visual dos textos, formulários e tabelas em `templates/index.html` e no registro do `README.md`, seguindo o padrão brasileiro.

### Registro de Desenvolvimento (04/12/2026)
**Desenvolvido por: Marcos Antônio Brito Dantas**

#### Atualizações e Correções (Interface Web - Etapa 5):
- **Atualização do Front-End (`templates/index.html`)**: Ajustei o template HTML para compatibilidade com a arquitetura orientada a objetos da Etapa 5. Antes o arquivo procurava dicionários e métricas antigas; agora ele consome diretamente o objeto `banco` e utiliza os métodos getters encapsulados das classes (`get_numero()`, `get_nome()`, `get_cpf()`, `get_contas()`, `get_cliente()`, `get_saldo()` e `tipo()`).
- **Formulários Interativos no Navegador**: Adicionei os formulários de interação na página principal para permitir cadastrar clientes com abertura automática de conta, abrir novas contas para clientes existentes, realizar depósitos, saques, transferências entre contas, aplicar rendimento nas poupanças e buscar clientes por nome ou CPF.
- **Correção de Atributos e Encapsulamento**: Corrigi o acesso aos dados das contas e titulares na tabela de listagem do navegador para respeitar o encapsulamento das classes `ContaCorrente` e `ContaPoupanca`.
- **Documentação de Execução**: Adicionei o guia passo a passo de configuração do ambiente virtual, instalação do Flask e execução do sistema para Windows (CMD e PowerShell), Linux e macOS.

---

### Registro de Desenvolvimento (Etapa 5 - Classes e UML)
**Desenvolvido por: Mell Mass Ribeiro Melo**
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
