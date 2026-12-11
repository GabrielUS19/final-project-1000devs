# Assistente Virtual de Acolhimento e Navegação Administrativa

Projeto de agente conversacional desenvolvido como projeto final do **BootCamp 1000 DEVs – Aceleração**, iniciativa da **Johnson & Johnson** em parceria com o **Hospital Israelita Albert Einstein**, ministrada pela **SoulCode Academy**.

A proposta é demonstrar como um agente de IA pode apoiar a navegação administrativa de pacientes e acompanhantes de uma unidade fictícia de oncologia torácica. O protótipo responde dúvidas institucionais com base em um manual aprovado, aplica verificações de segurança à entrada e à saída e prevê encaminhamento para atendimento humano.

> **Demonstração acadêmica:** a Clínica Tech Nova, a unidade, os horários e os demais dados exibidos são fictícios. Este projeto não representa um serviço oficial do Hospital Israelita Albert Einstein ou da Johnson & Johnson, não substitui profissionais de saúde e não deve ser usado para atendimento real ou decisões clínicas.

## Deploy

A aplicação está disponível online em: https://final-project-1000devs.onrender.com/

## O que o projeto demonstra

- Conversação com escopo administrativo: horários, localização, preparo e navegação entre setores, conforme informações documentadas.
- Fluxo de agente orquestrado com **LangGraph**, com guardrail antes do modelo principal e validação da resposta antes do retorno.
- Consulta ao manual institucional armazenado no **Google Cloud Storage (GCS)**.
- Ferramenta para registrar encaminhamentos simulados à equipe humana, com protocolo e prioridade.
- API HTTP com **FastAPI** e interface web estática para o chat.
- Cuidados de privacidade e segurança definidos nos prompts, incluindo proteção contra prompt injection, exposição de dados de terceiros e conteúdo clínico fora de escopo.

## Como funciona

```text
Pessoa usuária
     │
     ▼
Frontend (HTML, CSS e JavaScript)
     │ POST /api/v1/auth/login → token Bearer
     │ POST /api/v1/agent/chat (autenticado)
     ▼
API FastAPI ──► Guardrail de entrada
                       │
             bloqueia ou libera
                       ▼
             Agente LangGraph ◄──► Manual institucional no GCS
                       │            Encaminhamento humano simulado
                       ▼
                Guardrail de saída
                       │
                       ▼
                 Resposta do chat
```

O guardrail classifica a mensagem e a resposta com saída estruturada. Se a entrada for bloqueada, o modelo principal não é acionado. O agente pode consultar trechos do manual e chamar a ferramenta de encaminhamento. O encaminhamento atual é **simulado**: gera um protocolo e registra os dados nos logs da aplicação, sem integrar com uma central ou equipe real.

## Tecnologias

- **Backend:** Python 3.13+, FastAPI, Uvicorn, Pydantic Settings.
- **Agente:** LangChain, LangGraph e modelos Gemini via integração Google/Vertex AI.
- **Conhecimento:** Google Cloud Storage, com cache em memória e validade configurável.
- **Frontend:** HTML, CSS e JavaScript sem framework.
- **Gerenciador de dependências:** `uv`.
- **Testes existentes:** `pytest`, `pytest-asyncio` e `httpx`.

## Estrutura do repositório

```text
backend/
├── app/
│   ├── agent/          # Grafo LangGraph e ferramentas do agente
│   ├── api/            # Rotas e dependências da API
│   ├── core/           # Configurações
│   ├── prompts/        # Instruções do agente e dos guardrails
│   ├── schemas/        # Modelos de entrada e saída
│   └── services/       # Execução do agente e acesso aos documentos
└── tests/              # Testes da API e do fluxo do agente
frontend/src/
├── index.html          # Página da demonstração
├── styles.css          # Estilos
└── app.js              # Interface de chat e integração com a API
```

## Pré-requisitos

- Python **3.13 ou superior**.
- [`uv`](https://docs.astral.sh/uv/).
- Projeto Google Cloud configurado para o Vertex AI e acesso ao modelo Gemini escolhido.
- Credenciais Google disponíveis para a aplicação.
- Bucket do Google Cloud Storage acessível com o documento indicado nas configurações.

## Configuração

1. Configure as credenciais do Google Cloud no ambiente seguindo a documentação de Application Default Credentials do Google. A identidade usada pela aplicação precisa ter permissão para invocar o Vertex AI e ler o objeto do bucket.
2. Crie `backend/.env` (não versionado) com as configurações necessárias. Exemplo:

   ```dotenv
   GOOGLE_PROJECT_ID=seu-id-de-projeto
   GCS_BUCKET_NAME=1000devs-agent-docs
   GCS_DOCS_FOLDER=documentos/
   ```

   `GOOGLE_PROJECT_ID` é necessário para inicializar os modelos e o cliente do GCS. O bucket e a pasta acima são os valores padrão do projeto; confirme se existem no seu ambiente. O serviço lê arquivos `.txt` e `.md` dessa pasta. Não coloque chaves ou segredos no repositório.

   Os modelos podem ser ajustados pelas variáveis `GUARDRAIL_MODEL_NAME` e `MAIN_MODEL_NAME`. Os nomes padrão estão definidos em `backend/app/core/config.py`. A configuração de cache do manual é `DOCS_CACHE_TTL_SECONDS` (padrão: 3600 segundos).

3. Disponibilize no GCS o manual institucional que será usado como fonte de conhecimento. O agente não tem um fallback local para esse documento; sem acesso ao GCS, consultas que dependam do manual não poderão ser respondidas com base institucional.

4. Configure o PostgreSQL e a conexão em `backend/.env`. Por padrão, a aplicação usa `localhost:5432`, banco `1000devs` e usuário `postgres`; crie o banco antes de iniciar a API. A aplicação cria as tabelas e um usuário inicial na primeira execução. Defina `DEFAULT_USER_EMAIL` e `DEFAULT_USER_PASSWORD` com os dados desejados para esse usuário. Se já existir um usuário com esse e-mail, a senha não será redefinida automaticamente.

## Executar localmente

Inicie a API em um terminal:

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

A API ficará em `http://127.0.0.1:8000`. A documentação interativa fica em `http://127.0.0.1:8000/docs`.

Em outro terminal, sirva o frontend estático:

```bash
cd frontend/src
python -m http.server 5500
```

Abra `http://127.0.0.1:5500`. O frontend envia as chamadas para `http://127.0.0.1:8000/api/v1`, configurado em `frontend/src/app.js` como `API_BASE_URL`.

Para hospedar frontend e backend separadamente, atualize `API_BASE_URL` em `frontend/src/app.js` para o endereço público da API, incluindo `/api/v1`, e configure `CORS_ORIGINS` no backend para permitir a origem pública do frontend.

## Endpoints principais

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/health` | Verificação simples de disponibilidade. |
| `GET` | `/api/v1/health` | Disponibilidade com nome e versão da aplicação. |
| `POST` | `/api/v1/auth/login` | Login OAuth2 com e-mail e senha; retorna token Bearer. |
| `POST` | `/api/v1/agent/chat` | Envia uma mensagem ao agente. |

Exemplo de requisição ao chat:

```json
{
  "message": "Qual é o horário de funcionamento do ambulatório?",
  "thread_id": null
}
```

O endpoint de chat exige `Authorization: Bearer <access_token>`. O frontend envia o formulário de login como `application/x-www-form-urlencoded`, usando `username` (e-mail) e `password`. A interface mantém uma conversa única por e-mail, sem ação para iniciar outra conversa. O histórico e o identificador da conversa ficam no `localStorage` do navegador; o grafo usa checkpoint em memória no processo da API, sem persistência durável entre reinicializações. Ao sair, o token é removido do navegador.

## Segurança e limites do protótipo

- O conteúdo do manual é a fonte institucional prevista para respostas administrativas; o agente não deve inventar regras ausentes da base.
- O escopo exclui diagnóstico, interpretação de exames e recomendação de tratamentos. O prompt orienta encaminhamento de dúvidas clínicas e relatos que exijam equipe humana.
- Os guardrails são verificações feitas por modelos e não garantem detecção perfeita de ataques ou conteúdo inadequado.
- A ferramenta de encaminhamento apenas simula o registro. Não existe integração com prontuário, agenda, equipe de saúde ou canal de emergência.
- O checkpoint do LangGraph é mantido em memória e o histórico no frontend é armazenado localmente no navegador. Isso não constitui armazenamento seguro ou sistema de prontuário.
- O frontend aponta para `localhost` e a configuração CORS da aplicação é voltada ao desenvolvimento. Uma implantação real exige configuração de segurança, privacidade, autenticação, infraestrutura e integrações apropriadas.

## Testes

Os testes automatizados estão em `backend/tests`. Para executá-los:

```bash
cd backend
uv run pytest
```

## Créditos

Projeto acadêmico para apresentação final do **BootCamp 1000 DEVs – Aceleração**, da Johnson & Johnson em parceria com o Hospital Israelita Albert Einstein, com formação ministrada pela SoulCode Academy.
