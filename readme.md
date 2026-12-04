# MentorIA

O **MentorIA** é uma plataforma educacional que utiliza Inteligência Artificial para auxiliar estudantes em seus estudos. A aplicação permite o envio de materiais em PDF e oferece um assistente educacional amigável, capaz de responder dúvidas e explicar conteúdos com base nos documentos fornecidos pelo próprio aluno.

**Acesse a aplicação:** https://mentor-ia-agent.vercel.app/chat

## Objetivo

Desenvolver um webservice para servir de ferramenta de apoio à aprendizagem que facilite a compreensão dos conteúdos acadêmicos, permitindo que os alunos interajam com seus próprios materiais de estudo por meio de uma interface com Inteligência Artificial.

## Tecnologias

**Backend**
- Python
- FastAPI
- SQLAlchemy
- Pydantic

**Banco de dados e armazenamento**
- Supabase
- PostgreSQL
- pgvector
- Supabase Storage
- Supabase Auth

**Inteligência Artificial**
- Google Gemini Embedding
- Groq
- RAG (Retrieval-Augmented Generation)

**Frontend**
- Angular
- TypeScript

**Ferramentas**
- Git e GitHub
- Swagger
- Vercel
- Render

## Estrutura do projeto

```text
mentorIA/
├── api/
│   ├── main.py                 # aplicação FastAPI e rotas
│   ├── auth.py                 # validação do token do Supabase e do domínio @eniac.edu.br
│   ├── schemas.py              # schemas Pydantic
│   ├── models.py               # modelos ORM (SQLAlchemy)
│   ├── database.py             # conexão com o PostgreSQL
│   ├── supabase_client.py      # cliente do Supabase (Auth e Storage)
│   ├── security.py             # hash de senha (bcrypt), não é usado pelas rotas atuais
│   ├── crud_legado.py          # CRUD antigo, sem autenticação, NÃO registrado no main.py
│   └── services/
│       ├── busca_semantica_service.py
│       ├── chat_service.py
│       ├── chunk_service.py
│       ├── conversa_service.py
│       ├── documento_service.py
│       ├── embedding_service.py
│       ├── llm_service.py
│       ├── pdf_service.py
│       ├── processamento_documento_service.py
│       └── storage_service.py
│
├── database/
│   ├── schema.sql              # criação das tabelas
│   ├── migracao_01_auth.sql    # ajustes para o login com Google
│   └── inserts.sql             # dados de exemplo
│
├── frontend/                   # aplicação Angular
│   ├── src/app/                # páginas, componentes e serviços
│   ├── src/environments/       # environment.ts e environment.prod.ts
│   └── vercel.json             # rotas da Vercel
│
├── sandbox/                    # scripts de teste manual dos serviços
├── .python-version             # versão do Python (3.14.5)
├── .env.example                # nomes das variáveis do backend
├── requirements.txt
└── readme.md
```

O arquivo `.env` (com as chaves reais) fica só na máquina de cada um e não é enviado ao GitHub.

## Configuração do ambiente

### 1. Clonar o repositório

```bash
git clone https://github.com/dearthaina/mentorIA.git
cd mentorIA
```

### 2. Criar e ativar o ambiente virtual

O projeto usa **Python 3.14.5** (definido no arquivo `.python-version`).

```bash
python -m venv venv
```

No Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

No Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Copie o arquivo `.env.example` para `.env` na raiz do projeto e preencha os valores:

```env
DATABASE_URL=
SUPABASE_URL=
SUPABASE_KEY=
GEMINI_API_KEY=
GROQ_API_KEY=
FRONTEND_ORIGIN=
```

As chaves devem ser preenchidas com as credenciais dos respectivos serviços.

| Variável | Onde é usada | Para quê |
|---|---|---|
| `DATABASE_URL` | `api/database.py` | Conexão com o PostgreSQL do Supabase. |
| `SUPABASE_URL` | `api/supabase_client.py` | Endereço do projeto Supabase (Auth e Storage). |
| `SUPABASE_KEY` | `api/supabase_client.py` | Chave do Supabase usada pelo backend. |
| `GEMINI_API_KEY` | `api/services/embedding_service.py` | Geração dos embeddings (Gemini). |
| `GROQ_API_KEY` | `api/services/llm_service.py` | Geração das respostas (Groq). |
| `FRONTEND_ORIGIN` | `api/main.py` | Endereços do frontend liberados no CORS, separados por vírgula. Se ficar vazia, o padrão é `http://localhost:4200`. |

### 5. Configurar o frontend

O frontend não usa `.env`. As configurações ficam em `frontend/src/environments/`:

- `environment.ts`: usado no desenvolvimento (`ng serve`).
- `environment.prod.ts`: usado no build de produção (`ng build`), que substitui o `environment.ts` por meio do `fileReplacements` do `angular.json`.

Os dois arquivos têm os mesmos campos:

| Campo | Para quê |
|---|---|
| `supabaseUrl` | Endereço do projeto Supabase. |
| `supabaseAnonKey` | Chave pública (anon / publishable) do Supabase. Nunca use a `service_role` no frontend. |
| `apiUrl` | Endereço da API FastAPI (local no `environment.ts`, Render no `environment.prod.ts`). |
| `dominioInstitucional` | Domínio aceito no login com Google. O backend também valida. |

## Configuração do banco de dados

O projeto utiliza o **Supabase PostgreSQL** como banco de dados relacional, com a extensão **pgvector** habilitada para armazenar e realizar buscas por similaridade entre embeddings.

O modelo relacional é composto pelas seguintes tabelas:

| Tabela | Responsabilidade |
|---|---|
| `usuario` | Armazena os dados dos alunos e sua identificação no Supabase Auth. |
| `documento` | Registra os arquivos PDF enviados pelos alunos. |
| `conversa` | Armazena as conversas realizadas com o assistente. |
| `mensagem` | Armazena as perguntas e respostas de cada conversa. |
| `conversa_documento` | Relaciona conversas e documentos. |
| `documento_chunk` | Armazena os trechos dos documentos e seus embeddings vetoriais. |

### Relacionamentos

- **Usuario → Documento:** um aluno pode cadastrar vários documentos.
- **Usuario → Conversa:** um aluno pode possuir várias conversas.
- **Conversa ↔ Documento:** relacionamento muitos para muitos, implementado pela tabela intermediária `conversa_documento`. Uma conversa pode utilizar vários documentos, e um documento pode estar associado a diferentes conversas.
- **Conversa → Mensagem:** uma conversa pode possuir várias mensagens.
- **Documento → DocumentoChunk:** um documento pode ser dividido em vários chunks.

A tabela `conversa_documento` utiliza uma chave primária composta por `id_conversa` e `id_documento`, evitando associações duplicadas entre uma conversa e um documento.

### Embeddings e busca vetorial

A tabela `documento_chunk` armazena:
- Identificação do documento;
- Número da página;
- Número sequencial do chunk;
- Conteúdo textual;
- Embedding vetorial de 768 dimensões.

Os embeddings são gerados pelo modelo `gemini-embedding-001` e armazenados utilizando o tipo `Vector(768)` do pgvector.

### Autenticação

A autenticação é realizada pelo Supabase Auth, utilizando login com Google.

O acesso é restrito a contas institucionais com domínio `@eniac.edu.br`. Após o primeiro acesso, o aluno deve concluir seu cadastro informando o RA.

O identificador do usuário no Supabase Auth é armazenado no campo `auth_uid` da tabela `usuario`.

### Preparando o Supabase

1. **Extensão vector:** em *Database > Extensions*, habilite a extensão `vector` (pgvector). Ela precisa estar ativa antes do `schema.sql`, porque a tabela `documento_chunk` usa o tipo `VECTOR(768)`.
2. **Tabelas:** no *SQL Editor*, execute nesta ordem:
   1. `database/schema.sql`
   2. `database/migracao_01_auth.sql` (permite `senha_hash` nulo e cria a coluna `auth_uid`; pode ser executada mais de uma vez)
3. **Storage:** crie o bucket `documentos-mentoria`, onde os PDFs são armazenados.
4. **Provedor Google:** em *Authentication > Sign In / Providers*, habilite o provedor **Google** com o Client ID e o Client Secret do Google Cloud.
5. **Redirect URLs:** em *Authentication > URL Configuration*, adicione os endereços para onde o login volta. O frontend redireciona para `/login`:
   - `http://localhost:4200/login`
   - `https://<seu-dominio>.vercel.app/login`

## Executando a API

Com o ambiente virtual ativado e as variáveis configuradas, execute na raiz do projeto:

```bash
python -m uvicorn api.main:app --reload
```

(Equivale a `uvicorn api.main:app --reload`. O comando precisa ser executado na raiz, e não dentro de `api/`.)

A API estará disponível em:

```text
http://127.0.0.1:8000
```

## Executando o frontend

Em outro terminal, dentro da pasta `frontend/`:

```bash
cd frontend
npm install
ng serve
```

O frontend estará disponível em:

```text
http://localhost:4200
```

Se o Angular CLI não estiver instalado globalmente, use `npm start` no lugar de `ng serve`.

## Swagger

A documentação interativa da API pode ser acessada pelo endereço:

```text
http://127.0.0.1:8000/docs
```

## Endpoints da API

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/` | Verifica o funcionamento da API. |
| GET | `/health` | Verificação de saúde usada pelo Render (sem login e sem acessar o banco). |
| GET | `/me` | Consulta os dados da sessão do aluno. |
| POST | `/me/cadastro` | Conclui o cadastro do aluno com RA. |
| POST | `/conversas` | Cria uma nova conversa com até 5 PDFs (máximo de 20 MB cada). |
| GET | `/conversas` | Lista as conversas do aluno. |
| GET | `/conversas/{id_conversa}` | Consulta uma conversa e seus documentos. |
| GET | `/conversas/{id_conversa}/mensagens` | Lista as mensagens da conversa. |
| POST | `/conversas/{id_conversa}/perguntas` | Envia uma pergunta e recebe a resposta da IA. |

As requisições protegidas (todas, exceto `GET /` e `GET /health`) utilizam o token de acesso do Supabase no cabeçalho `Authorization: Bearer`.

## Como a resposta é gerada (RAG)

O MentorIA utiliza RAG para fundamentar as respostas da Inteligência Artificial nos materiais enviados pelos alunos.

O processo acontece nas seguintes etapas:

1. **Upload:** o aluno envia arquivos PDF, que são armazenados no Supabase Storage.
2. **Extração:** o PyPDF extrai o conteúdo textual dos documentos, preservando a identificação das páginas.
3. **Divisão em chunks:** o conteúdo é dividido em trechos menores, com sobreposição entre eles para preservar o contexto.
4. **Geração de embeddings:** o Gemini transforma os trechos em representações vetoriais de 768 dimensões.
5. **Armazenamento:** os textos e seus embeddings são armazenados no PostgreSQL por meio do pgvector.
6. **Busca semântica:** quando o aluno faz uma pergunta, o sistema gera seu embedding e busca os trechos mais relevantes, considerando somente os documentos associados àquela conversa.
7. **Geração da resposta:** os trechos recuperados são enviados ao modelo de linguagem da Groq junto com as instruções do assistente e o contexto da conversa.
8. **Retorno:** a API devolve a resposta, a pergunta e as fontes utilizadas, incluindo os documentos e as páginas correspondentes.

Dessa forma, o assistente utiliza os materiais disponibilizados pelo usuário como base para responder às perguntas, buscando manter as respostas contextualizadas e fundamentadas nas fontes recuperadas.

## Banco de dados

A comunicação com o PostgreSQL é realizada por meio do SQLAlchemy, utilizando modelos ORM para representar as tabelas e seus relacionamentos.

Os schemas do Pydantic são utilizados para validar os dados recebidos e estruturar as respostas da API.

Entre os principais schemas estão:

- `CadastroEntrada`: valida os dados de cadastro do aluno.
- `PerguntaEntrada`: valida as perguntas enviadas ao assistente.
- `UsuarioSaida`: estrutura os dados do usuário.
- `SessaoSaida`: informa se o aluno já concluiu o cadastro, com seu e-mail e nome.
- `DocumentoSaida`: estrutura os dados de um documento.
- `ConversaSaida`: estrutura os dados das conversas e documentos associados.
- `MensagemSaida`: estrutura as mensagens.
- `RespostaSaida`: organiza a pergunta, a resposta e as fontes utilizadas.
- `FonteSaida`: identifica os documentos e páginas utilizados como referência.

## Publicação

### Backend no Render (Web Service)

| Campo | Valor |
|---|---|
| Root Directory | (vazio, raiz do repositório) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn api.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |

A versão do Python é lida do arquivo `.python-version`.

Variáveis de ambiente (*Environment*): `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY` e `FRONTEND_ORIGIN` (com o domínio da Vercel, sem barra no final).

### Frontend na Vercel

| Campo | Valor |
|---|---|
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist/frontend/browser` |

O frontend não precisa de variáveis de ambiente na Vercel: as configurações de produção ficam em `frontend/src/environments/environment.prod.ts`. O `frontend/vercel.json` direciona todas as rotas para `index.csr.html`, pois todas as páginas são renderizadas no navegador.

Depois de publicar, adicione o domínio da Vercel em `FRONTEND_ORIGIN` no Render e em *Redirect URLs* no Supabase.

## Desenvolvimento

O projeto é desenvolvido de forma colaborativa, com versionamento de código pelo Git e GitHub.

O backend é responsável pela autenticação, processamento dos documentos, integração com os serviços de Inteligência Artificial, recuperação de informações e comunicação com o banco de dados.

O frontend é desenvolvido em Angular e TypeScript, sendo responsável pela interface e interação com o aluno.
