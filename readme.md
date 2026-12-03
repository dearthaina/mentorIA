# MentorIA

O **MentorIA** é um projeto com o objetivo de criar uma plataforma de apoio aos estudos utilizando **Inteligência Artificial**.

A proposta é permitir que estudantes façam o upload de documentos de estudo, como PDFs, e possam interagir com o conteúdo por meio de uma conversa com a IA, facilitando a compreensão e revisão dos materiais.

O projeto está sendo desenvolvido inicialmente com foco em uma arquitetura baseada em **API + Banco de Dados**, com possibilidade de integração futura com a aplicação web e os serviços de Inteligência Artificial.

# Objetivo

O MentorIA busca facilitar o estudo a partir dos próprios materiais do aluno.

A ideia é que o estudante possa:

* Enviar materiais de estudo em PDF;
* Fazer perguntas sobre o conteúdo do documento;
* Manter uma conversa relacionada a cada documento;
* Consultar conversas anteriores;
* Solicitar explicações mais simples ou mais aprofundadas;
* Organizar documentos e conversas de estudo.

# Tecnologias

* Python
* FastAPI
* SQLAlchemy
* PostgreSQL
* Supabase
* Uvicorn
* Psycopg
* Git e GitHub

# Estrutura do projeto

```text
mentorIA/
│
├── api/
│   ├── main.py            # endpoints autenticados
│   ├── auth.py            # validação do token Supabase e domínio @eniac.edu.br
│   ├── schemas.py
│   ├── models.py
│   ├── database.py
│   ├── supabase_client.py
│   ├── crud_legado.py     # CRUD antigo, NÃO registrado
│   └── services/          # storage, PDF, chunks, embeddings, busca pgvector, LLM
│
├── database/
│   ├── schema.sql
│   ├── inserts.sql
│   └── migracao_01_auth.sql
│
├── frontend/              # Angular
├── sandbox/               # scripts de teste manual
│
├── requirements.txt
├── .env
└── readme.md
```

# Configuração do ambiente

## 1. Clonar o projeto

```bash
git clone https://github.com/dearthaina/mentorIA.git
```

Depois, entre na pasta:

```bash
cd mentorIA
```

## 2. Criar o ambiente virtual

No Windows:

```powershell
python -m venv venv
```

## 3. Ativar o ambiente virtual

No PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

No Prompt de Comando:

```cmd
venv\Scripts\activate
```

## 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

# Configuração do banco de dados

A API utiliza a variável de ambiente `DATABASE_URL` para realizar a conexão com o PostgreSQL.

Na raiz do projeto, crie um arquivo chamado:

```text
.env
```

Adicione a URL de conexão fornecida pelo banco de dados:

```env
DATABASE_URL=sua_url_de_conexao
```

O arquivo `.env` contém informações de acesso ao banco de dados e não deve ser enviado para o GitHub.

Além de `DATABASE_URL`, a API usa `SUPABASE_URL`, `SUPABASE_KEY`, `GEMINI_API_KEY` e `GROQ_API_KEY`.
Opcionalmente, `FRONTEND_ORIGINS` define as origens liberadas no CORS (separadas por vírgula; padrão `http://localhost:4200`).

## Migração de autenticação

Antes de usar o login com Google, execute uma vez no SQL Editor do Supabase:

```text
database/migracao_01_auth.sql
```

Ela permite `senha_hash` nulo e cria a coluna `usuario.auth_uid`.

# Executando a API

Com o ambiente virtual ativado, execute **a partir da raiz do projeto**:

```powershell
uvicorn api.main:app --reload
```

Todos os imports usam o prefixo `api.` (ex.: `from api.models import Usuario`), por isso o comando deve ser executado da raiz.

A API ficará disponível em:

```text
http://127.0.0.1:8000
```

# Swagger

O FastAPI disponibiliza automaticamente uma interface para testar os endpoints.

Acesse:

```text
http://127.0.0.1:8000/docs
```

Para testar rotas protegidas no Swagger, use o botão **Authorize** com o access token do Supabase.

# Endpoints da API

## Autenticação

O login é feito no frontend com o Google, via Supabase Auth. Toda rota (exceto `GET /`) exige o cabeçalho:

```text
Authorization: Bearer <access token do Supabase>
```

O servidor valida o token no Supabase e aceita apenas e-mails `@eniac.edu.br`.

| Situação | Código |
| -------- | ------ |
| Sem token, token inválido ou expirado | 401 |
| E-mail fora de `@eniac.edu.br` | 403 |
| Login válido, mas RA ainda não cadastrado | 403 (`codigo: cadastro_pendente`) |
| Conversa inexistente ou de outro usuário | 404 |

## Sessão e cadastro

| Método | Endpoint | Função |
| ------ | -------- | ------ |
| GET | `/me` | Dados do login e se o cadastro (RA) já foi concluído |
| POST | `/me/cadastro` | Primeiro acesso: informa o RA (`{"ra": "...", "nome": "opcional"}`) |

## Conversas

| Método | Endpoint | Função |
| ------ | -------- | ------ |
| POST | `/conversas` | Cria conversa a partir de PDFs (`multipart/form-data`: `arquivos`, `titulo` opcional) |
| GET | `/conversas` | Lista as conversas do aluno |
| GET | `/conversas/{id_conversa}` | Consulta uma conversa e seus documentos |
| GET | `/conversas/{id_conversa}/mensagens` | Histórico de mensagens |
| POST | `/conversas/{id_conversa}/perguntas` | Faz uma pergunta (`{"pergunta": "..."}`) e recebe a resposta com as fontes |

Limites de upload: até **5 PDFs** por conversa e **20 MB** por arquivo. O conteúdo é conferido (assinatura `%PDF-`), não só a extensão.

## Como a resposta é gerada (RAG)

1. Cada PDF é enviado ao Supabase Storage, tem o texto extraído, dividido em chunks e transformado em embeddings (Gemini, em lotes de 50).
2. Os chunks e embeddings ficam na tabela `documento_chunk` (pgvector).
3. A cada pergunta, o pgvector busca por similaridade de cosseno (`busca_semantica_service.py`) apenas entre os chunks dos documentos daquela conversa (`conversa_documento`), garantindo que um aluno nunca recebe trechos de PDFs de outro. Em perguntas de acompanhamento ("explique o primeiro"), uma segunda busca inclui a pergunta e a resposta anteriores, e os resultados são unidos.
4. Os trechos mais relevantes e as últimas mensagens da conversa são enviados ao Groq, que gera a resposta.

O CRUD antigo, sem autenticação, foi mantido em `api/crud_legado.py` apenas como referência e **não é registrado** na API.

# Banco de dados

O banco de dados PostgreSQL possui as seguintes entidades principais:

* `usuario`
* `documento`
* `conversa`
* `mensagem`

Os relacionamentos principais são:

```text
usuario
   |
   +-- documento
   |      |
   |      +-- conversa
   |             |
   |             +-- mensagem
   |
   +-- conversa
```

O script de criação das tabelas está disponível em:

```text
database/schema.sql
```

# Desenvolvimento

O projeto está sendo desenvolvido de forma incremental, com a API preparada para futuras integrações com:

* aplicação web;
* serviços de Inteligência Artificial;
* processamento de documentos;
* autenticação e controle de acesso.

________________________________________________________________________________________________________________________________________________________________________
