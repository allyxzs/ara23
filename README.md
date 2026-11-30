<div align="center">
  <img src="assets/ara-23-logo.png" alt="Logo Ara 23" width="340" />
  <h1>Ara 23</h1>
  <p><strong>Deep Research Agent com citações verificáveis</strong></p>
  <p>Pesquise perguntas complexas, acompanhe as evidências e revise cada citação antes de confiar na síntese.</p>
  <p>
    <img src="https://img.shields.io/badge/status-MVP-8b9cff?style=flat-square" alt="MVP" />
    <img src="https://img.shields.io/badge/Python-FastAPI-8b9cff?style=flat-square&logo=python&logoColor=white" alt="Python FastAPI" />
    <img src="https://img.shields.io/badge/Workflow-LangGraph-b69aff?style=flat-square" alt="LangGraph" />
    <img src="https://img.shields.io/badge/Frontend-React-72c9e8?style=flat-square&logo=react&logoColor=white" alt="React" />
  </p>
</div>

---

## Visão do produto

O Ara 23 transforma uma pergunta ampla em subperguntas, pesquisa fontes web e separa o trabalho em três etapas: **pesquisador**, **crítico** e **redator**. O relatório liga cada afirmação a uma ou mais fontes e mostra ressalvas e uma pontuação de confiança para orientar a revisão humana.

> O score é uma heurística de triagem, não uma probabilidade calibrada nem garantia de veracidade. Abra as fontes originais e confira contexto, autoria e data.

## Prévia

![Prévia da interface Ara 23](docs/ara23-preview.svg)

A interface abre em modo de demonstração para apresentar o fluxo. O conteúdo e as fontes com domínio `example.org` são **fictícios e ilustrativos**; não são resultados de pesquisa. O modo real exige um provedor de busca configurado.

## O que já funciona

- Pergunta de pesquisa com divisão em subperguntas.
- Busca web por Tavily ou Serper.
- Grafo LangGraph com três agentes sequenciais.
- Crítica das evidências com filtros para impedir citações a IDs inexistentes.
- Afirmações com chips clicáveis que selecionam a fonte correspondente.
- Evidências com link direto para abrir a página original.
- Indicador de confiança, ressalvas e limitações do relatório.
- Síntese opcional com modelo OpenAI ou endpoint compatível.
- Interface responsiva em português, modo de demonstração e cópia do relatório.
- API FastAPI com documentação interativa em `/docs`.

## Como a pesquisa é montada

```mermaid
flowchart LR
    Q[ pergunta ] --> R[ Pesquisador ]
    R -->|subperguntas e resultados| C[ Crítico ]
    C -->|afirmações sustentadas| W[ Redator ]
    W --> O[ Relatório com fontes ]
```

O crítico recebe os trechos e identificadores das fontes encontrados pelo pesquisador. A validação da API descarta qualquer afirmação que use IDs de fonte desconhecidos. Quando não há suporte suficiente, o sistema informa a limitação em vez de anexar uma referência inventada.

## Stack

| Camada | Tecnologias |
| --- | --- |
| Interface | React, Vite, Lucide |
| API | Python, FastAPI, Pydantic |
| Orquestração | LangGraph, três nós/agentes |
| Busca | Tavily ou Serper |
| Síntese opcional | LangChain OpenAI, endpoint compatível opcional |

## Executar localmente

### 1. API

```bash
cd backend
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

Adicione uma chave de busca ao `backend/.env` (`TAVILY_API_KEY` ou `SERPER_API_KEY`). Para usar síntese por modelo, configure também `OPENAI_API_KEY`. Sem modelo, o Ara 23 exibe trechos encontrados, sem fingir que são uma síntese contextual.

```bash
uvicorn app.main:app --reload --port 8000
```

### 2. Interface

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Abra `http://localhost:5173`. O endpoint padrão da interface é `http://localhost:8000`; altere `VITE_API_URL` se a API estiver em outro endereço.

## Variáveis de ambiente

| Variável | Obrigatória | Uso |
| --- | --- | --- |
| `TAVILY_API_KEY` | Uma chave de busca é necessária para pesquisa real | Busca Tavily |
| `SERPER_API_KEY` | Uma chave de busca é necessária para pesquisa real | Busca Serper, quando `SEARCH_PROVIDER=serper` |
| `SEARCH_PROVIDER` | Não | `tavily` (padrão) ou `serper` |
| `OPENAI_API_KEY` | Não | Ativa divisão e síntese com modelo |
| `OPENAI_MODEL` | Não | Modelo do LangChain OpenAI |
| `OPENAI_BASE_URL` | Não | Endpoint OpenAI compatível |
| `MAX_SEARCH_RESULTS` | Não | Limite configurado; padrão 6 |

## API

- `GET /api/health` — estado da API e configuração de provedores.
- `POST /api/research` — pesquisa e relatório.

Exemplo de corpo:

```json
{
  "question": "Quais fatores influenciam a adoção de energia solar residencial?",
  "max_sources": 6
}
```

A resposta contém `subquestions`, `claims`, `sources` e `limitations`. Cada `claim.source_ids` aponta a IDs presentes em `sources`; os links estão no campo `url` de cada fonte.

## Estrutura

```text
ara-23/
├── assets/              # Logo fornecida
├── backend/
│   └── app/              # API, busca e grafo LangGraph
├── docs/                 # Prévia visual para o README
└── frontend/
    └── src/              # Interface de pesquisa e evidências
```

## Limites conhecidos

- Resultados de busca e páginas podem mudar, estar indisponíveis ou conter erros.
- O score combina sinais heurísticos e resposta do modelo; precisa de validação humana.
- A crítica do agente não substitui leitura da fonte original.
- O MVP não persiste histórico e não baixa páginas completas: a análise usa trechos retornados pelo provedor de busca.
- Não envie perguntas com dados pessoais ou confidenciais para provedores externos sem revisar suas políticas.

---

<div align="center"><sub>Ara 23 · Pesquise com rastreabilidade. Revise com contexto.</sub></div>
