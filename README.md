# DevMate: AI GitHub Repository Assistant

DevMate reads any GitHub repository and answers questions about its code, with the source files cited. It also triages new GitHub issues automatically (label, priority, reasoning) and exposes its tools over MCP, so clients like Claude Desktop can use it directly.

It ships with four ways to use it: a **web frontend**, a **REST API**, a **CLI**, and a **terminal chatbot**. All four sit on top of the same LangGraph agent.

## Features

- **RAG over repositories**: clone → chunk → embed → retrieve, using language-aware text splitting and ChromaDB with local embeddings.
- **Multi-repo isolation**: every chunk carries repo metadata, so questions about one repository never pull code from another. Re-indexing a repo replaces its old chunks, so no duplicates build up.
- **LangGraph ReAct agent** with 6+ custom tools: code search, GitHub issue lookup, similar-issue search, issue triage and automated commenting. LLMs are served through Groq.
- **Automatic issue triage**: structured LLM output (Pydantic) returns a label, a priority and the reasoning. It runs from signature-verified GitHub webhooks, with the work done in background tasks.
- **MCP server**: the agent's tools can be called from Claude Desktop and any other MCP client.
- **Web frontend**: a single-page UI to index repos, chat with a repo and triage issues (see below).

## Architecture

```mermaid
flowchart LR
    subgraph Interfaces
        W[Web frontend]
        A[REST API / FastAPI]
        C[CLI / Typer]
        T[Terminal chatbot]
        M[MCP server]
    end
    Interfaces --> G[LangGraph ReAct agent]
    G --> R[RAG retriever]
    G --> GH[GitHub API tools]
    R --> V[(ChromaDB)]
    I[Ingest: clone, chunk, embed] --> V
    WH[GitHub webhook] --> A
    A --> TR[Issue triage]
    TR --> G
```

## Tech stack

Python, LangChain, LangGraph, FastAPI, ChromaDB, Groq, MCP, GitHub API, Pydantic, Typer. The frontend is plain HTML, CSS and JavaScript with no build step.

## Setup

```bash
git clone https://github.com/Arundhakad03/devmate.git
cd devmate
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root (never commit it):

```
GROQ_API_KEY=<your key>
GITHUB_TOKEN=<your token>
WEBHOOK_SECRET=<your secret>
```

> Check the variable names above against the ones your code reads and adjust.

Git must be installed on your machine, because repositories are cloned during indexing.

## Usage

### 1. Index a repository

```bash
python cli.py index https://github.com/<user>/<repo>.git
```

Index as many repositories as you like. Each stays isolated from the others.

### 2. Chat in the terminal

```bash
python chat.py
```

The chatbot keeps conversation history, so follow-up questions work.

### 3. Web frontend

Start the API server:

```bash
uvicorn <api_file>:app --reload
```

Then open `frontend/index.html` in a browser (or visit the server address if the API serves the `frontend/` folder).

What you can do in the UI:

- **Pick a repo** from the list of indexed repositories, or leave it empty to search all of them.
- **Add a repo** by pasting its GitHub URL.
- **Ask** questions about the code. Answers show the files they came from.
- **Triage an issue** by entering `owner/name` and an issue number to get a label, a priority and the reasoning.

The API routes the frontend calls are set in the `CONFIG` block at the top of the script in `frontend/index.html`. If your routes differ, change them there.

If you open the HTML file straight from disk, the API must allow cross-origin requests (FastAPI `CORSMiddleware`). When the API serves the frontend itself (`StaticFiles`), this is not needed.

### 4. REST API and webhook

The FastAPI app exposes the agent over HTTP. Interactive docs are at `http://127.0.0.1:8000/docs`.

To enable automatic triage, add a GitHub webhook for **Issues** events that points at your server's webhook route, using the same secret as `WEBHOOK_SECRET`. Incoming requests are verified by signature before anything runs.

### 5. MCP server (Claude Desktop)

Add DevMate to your MCP client config, then restart the client:

```json
{
  "mcpServers": {
    "devmate": {
      "command": "python",
      "args": ["<full path to>/mcp_server.py"]
    }
  }
}
```

The client can then call tools such as `indexed_repos`, `ask_repo`, `search_github_issue` and `triage_github_issue`.

## Project structure

```
devmate/
├── agent.py        # LangGraph ReAct agent and its tools
├── ingest.py       # clone, load and chunk repository files
├── RAG.py          # retrieval logic
├── cli.py          # Typer CLI
├── chat.py         # terminal chatbot with history
├── mcp_server.py   # MCP server
├── <api_file>.py   # FastAPI app and webhook
├── frontend/
│   └── index.html  # web frontend
└── requirements.txt
```

> Edit this tree to match your real files.

## How it works

1. **Ingest**: the repo is cloned, files are loaded and split into chunks by language. Chunks are embedded locally and stored in ChromaDB with the repo name as metadata.
2. **Retrieve**: for a question, the agent searches only the chosen repo's chunks (a metadata filter) and gets the best matches.
3. **Answer**: the LangGraph ReAct agent decides which tool to call, reads the results and writes an answer with its sources.
4. **Triage**: a webhook event or a manual request fetches the issue and the LLM returns a Pydantic-validated label, priority and reasoning.

## Status

Under active development.

## Author

Arun Dhakad. [GitHub](https://github.com/Arundhakad03)
