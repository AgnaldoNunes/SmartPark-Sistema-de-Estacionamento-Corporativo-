# SmartPark - Sistema de Estacionamento Corporativo

O **SmartPark** é um sistema de gerenciamento de estacionamento corporativo que utiliza Django no backend, React no frontend e três bancos de dados: PostgreSQL, Redis e MongoDB.

## Funcionalidades do Sistema

O sistema SmartPark oferece funcionalidades para o gerenciamento de reservas, veículos e eventos.

- Cadastro e autenticação
- Perfil personalizado
- Adição e edição de veículos do usuário
- Criação de reservas
   - Seleção de data e tipo
   - Escolha da vaga em mapa interativo
- Notificações de reservas e filas de espera
- Visualização de reservas ativas e passadas
   - Simulação de ações de "confirmar entrada" e "confirmar saída"
- Sistema de pagamentos
- Criação de eventos com múltiplos participantes
   - Geração automática de reservas para todos os convidados
   - Gerenciamento de fila de espera quando as vagas estão esgotadas para um evento
   - Notificações automáticas quando uma vaga é liberada
   - Simulação de evento concluído ou cancelado

## Execução do sistema

O passo a passo para instalações das dependências está descrito nos tópicos abaixo do README. *Não se esqueça de seguir as instruções antes de iniciar o sistema.*

Após concluir todas as etapas de configuração, inicie o sistema:

- **Backend**

Inicie o servidor Django na pasta `server`:

   `python manage.py runserver`

Acesse no navegador: http://localhost:8000

- **Frontend**

Inicie a API React na pasta `smartpark-frontend`:

   `npm start`

Acesse no navegador: http://localhost:3000

# INSTRUÇÕES DE INSTALAÇÃO

## INSTALAÇÕES DOS BANCOS

### PostgreSQL

- Atualização do sistema:

`sudo apt update`

`sudo apt upgrade -y`

- Instalação:

`sudo apt install postgresql postgresql-contrib -y`

- Execução:

`sudo systemctl start postgresql`

- Status:

`sudo systemctl status postgresql`

### Redis

- Atualização do sistema:

`sudo apt update`

`sudo apt upgrade -y`

- Instalação:

`sudo apt install redis-server -y`

- Execução:

`sudo systemctl start redis`

- Status:

`sudo systemctl status redis`

### MongoDB

- Atualização do sistema:

`sudo apt update`

`sudo apt upgrade -y`

- Instalação:

`sudo apt install -y wget gnupg`

`wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg`

`echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu $(lsb_release -cs)/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list`

`sudo apt update`

`sudo apt install -y mongodb-org`

- Execução:

`sudo systemctl start mongod`

- Status:

`sudo systemctl status mongod`

## PASSOS OBRIGATÓRIOS ANTES DA EXECUÇÃO DO PROJETO

### Limpeza dos bancos NoSQL:

#### Redis:

`redis-cli`

`FLUSHALL`

`EXIT`

#### MongoDB:

`mongosh`

`use smartpark_nosql`

`db.dropDatabase()`

`exit`

### Criar usuário e banco no PostgreSQL:

`sudo -u postgres psql`

`CREATE USER postgres WITH PASSWORD 'admin';` ou `ALTER USER postgres WITH PASSWORD 'admin';`

`CREATE DATABASE smartpark;`

`exit`

## COMO EXECUTAR O FRONTEND DO PROJETO 

### Pré-requisitos
- Node.js instalado: https://nodejs.org 

- Instale as dependências (se houver outras depois): npm install axios

### Execução do frontend

- Acesse a pasta do frontend:

`cd smartpark-frontend`

- Para instalar as dependências:

`npm i`

- Para iniciar a interface React

`npm start`

- A aplicação abrirá automaticamente em: http://localhost:3000

### Integração com o backend Django

- Certifique-se de que a API Django está rodando em http://localhost:8000

## COMO EXECUTAR O BACKEND DO PROJETO 

### Pré requisitos

- MongoDB instalado (baixe em: https://www.mongodb.com/try/download/community)

- PostgreSQL instalado (https://www.postgresql.org/download/)

### Instalação

1. Instale as dependências:

   `pip install -r requirements.txt`

2. Configure o banco de dados:

   `python manage.py makemigrations`

   `python manage.py migrate`

### Execução

1. Acesse a pasta do backend:

   `cd server`

2. Inicie o servidor Django:

   `python manage.py runserver`

3. Acesse no navegador:
   http://localhost:8000

## POPULAR BANCOS

`Atenção`: certifique-se que as instalações do backend e as configurações dos bancos PostgreSQL e Redis estão completas.

- Popular primeiro SQL:

`cd server/`

`python scripts_sql/populate.py`

*Obs: esse script é responsável por popular o sistema com usuários, veículos e vagas. Mas a criação de novos **usuários ou veículos** (exceto as vagas, pois são populadas pelos scripts) também é possível dentro do sistema.*

- Popular Redis (OBRIGATÓRIO):

`cd server/`

`python scripts_redis/inicializa_redis_vagas.py`

As vagas de estacionamento são registradas no Redis, é necessário inicializar antes de executar o projeto.

**A partir desse ponto do tutorial, você já consegue rodar a aplicação do SmartPark.**

### Observação

O backend oferece endereços para acessar as funções do sistema, como estes:

- /api/criar-reserva/ — para criar uma nova reserva

- /api/confirmar-entrada/ — para confirmar a entrada do carro

- /api/confirmar-saida/ — para confirmar a saída do carro

- /api/criar-evento/ — para criar eventos no estacionamento

- /api/recibos/pagar/ — para pagar um recibo

Importante: Se você abrir só http://localhost:8000 no navegador, não verá nada, porque o backend é uma API. Use http://localhost:8000 + algum dos endereços acima para acessar a interface do Postman. Você pode usar o Postman para enviar uma requisição em JSON para a API do backend. Depois, o Postman mostra a resposta da API na mesma interface, permitindo ver os dados que o backend retornou.

### Acesso admin
- Crie um super usuário para acessar a página de admin: `python manage.py createsuperuser`
- URL: http://localhost:8000/admin
- Usuário: admin
- Senha: admin

## TESTANDO O MONGODB 

1. Verifique se o MongoDB está rodando:

   `mongosh`

2. Conecte-se ao banco do projeto:

   `use smartpark_nosql`

3. Visualize os eventos cadastrados:

   `db.eventos.find().pretty()`

4. Para sair:

   `exit`

## TESTANDO O REDIS

1. Verificar se o Redis está em execução:

   `sudo service redis-server status`

2. Inicialização do Redis se não estiver executando:

   `sudo service redis-server start`

3. Acesse o cliente do Redis:

   `redis-cli`

4. Liste todas as chaves:

   `keys *`

5. Para sair:

   `exit`

## TESTANDO A API

### Scripts para testar a API 

Localizados em `server/api/scripts`:

`criar_reserva.py`

Script para criar uma nova reserva via API.

`confirmar_entrada.py`

Script para confirmar a entrada na reserva, enviando dados de QR code e placa.

`confirmar_saida.py`

Script para confirmar a saída do veículo.

`criar_evento.py`

Script para criar eventos no sistema.

`pagar_recibo.py`

Script para simular o pagamento de um recibo.

Esses scripts utilizam a biblioteca requests para enviar requisições HTTP para os endpoints da aplicação e ajudam no desenvolvimento e depuração das funcionalidades.

Cada script pode ser executado diretamente com o Python:

`python server/api/scripts/nome_do_script.py`

Os scripts utilizam dados fixos. Certifique-se de que os dados (ex: usuários, veículos, reservas) existem no banco.

Você pode modificar os scripts para testar com outros dados, conforme necessário.

### Comando para executar os testes do Redis 

Localizado em `server/api/tests/test_redis.py`:

`python manage.py test api.tests.test_redis`

# ESTRUTURA DO PROJETO

## BACKEND

O projeto Django está organizado dentro da pasta server com a seguinte estrutura principal:

`server/`

Contém arquivos principais do Django como settings.py, urls.py, wsgi.py, etc.

`server/api/`

Aplicação principal da API Django, com os seguintes subdiretórios:

`migrations/`

Arquivos gerados automaticamente para versionamento das alterações no banco de dados.

`scripts/`

Scripts Python usados para testar a API, como confirmação de entrada, confirmação de saída, criação de eventos, criação de reservas, pagamento de recibos, entre outros. Estes scripts simulam requisições à API enviando dados no formato JSON, facilitando testes automáticos e manuais.

`serializers/`

Contém os serializers do Django REST Framework, responsáveis por converter os dados dos modelos (models.py) em JSON e vice-versa, permitindo que a API envie e receba informações no formato adequado.

`services/`

Camada onde ficam as funções principais da aplicação, como criar_reserva, criar_evento, e outras lógicas. Essas funções manipulam os dados e interagem com os modelos.

`tests/`

Testes unitários da aplicação para garantir que funcionalidades específicas estão funcionando conforme esperado.

`utils/`

Utilitários e helpers, como o mongo_utils.py que inicializa o cliente MongoDB para operações com o banco NoSQL.

`views/`

As views do Django que recebem as requisições HTTP, validam dados, chamam as funções do serviço (services) e retornam as respostas da API. Elas atuam como controladoras, ligando os serializers, models e services.

`server/scripts_sql/`

Contém scripts SQL usados para popular o banco de dados PostgreSQL com dados iniciais (ex.: usuários, funcionários, vagas, veículos). Esses scripts facilitam a criação de registros para testes e desenvolvimento.

`server/scripts_redis/`

Contém o código populate.py que adiciona algumas variáveis para as seguintes colunas: vaga_id, status, tipo, placa, cpf, hora_entrada. Essas variáveis tem como objetivo facilitar durante o desenvolvimento do projeto.

## FRONTEND

O frontend do projeto está localizado na pasta

   `smartpark-frontend`

,desenvolvido com React. A estrutura principal é organizada da seguinte forma:

`smartpark-frontend/public/`

Contém arquivos estáticos, como o index.html, ícones, imagens e outros assets utilizados pela aplicação.

`smartpark-frontend/src/`

Pasta principal do código-fonte da aplicação React. Dentro dela, há os seguintes elementos:

`App.js`

Arquivo principal da aplicação. Ele é responsável por definir a estrutura geral da interface, incluindo a renderização dos componentes principais da aplicação.

`api.js`

Arquivo que centraliza as funções responsáveis por realizar requisições HTTP para o backend (API Django). Ele possui chamadas como login, cadastro, criação de reservas, eventos, entre outras.

`components/`

Contém os componentes React que representam as principais telas e funcionalidades da interface. Cada componente geralmente está relacionado a uma funcionalidade específica do sistema, como:

- Tela de Login
- Tela de Cadastro de Usuário
- Tela de Meu Perfil
- Tela de Meus Veículos
- Tela de Criar Reserva
- etc







