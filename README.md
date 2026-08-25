# Enterprise IT Asset Management Knowledge Graph for Dell Infrastructure Assets

A POC project demonstrating StarDog knowledge graph capabilities for managing Dell IT infrastructure assets.

## 🚀 How to Run This App (Backend + Frontend)

The app has two parts:

| Service  | Tech               | Default URL             | Required?                              |
|----------|--------------------|--------------------------|-----------------------------------------|
| Backend  | FastAPI (Python)   | http://localhost:8000    | Always                                   |
| Frontend | React + Vite       | http://localhost:5173    | Only if you want live-reload dev mode    |

The frontend is already pre-built into `frontend/dist/`, and the backend serves
those static files at `http://localhost:8000`. **So in the common case you only
need to run the backend** — there's no separate frontend process to start.

### Option A — Just run the app (recommended, one command)

```powershell
# 1) Install Python dependencies (one-time)
pip install -r requirements.txt

# 2) Create your .env file (one-time) and add your GROQ_API_KEY
copy .env.example .env
notepad .env

# 3) Start the backend (also serves the frontend)
uvicorn backend.main:app --reload --port 8000
```

Then open **http://localhost:8000** in your browser. That's it — both
"services" are covered by this single backend process.

### Option B — Dev mode with hot-reload (only if editing frontend code)

Run these in **two separate PowerShell terminals**, at the same time:

**Terminal 1 — Backend:**
```powershell
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

Then open **http://localhost:5173** (the Vite dev server; it proxies `/api/*`
calls to the backend on port 8000). When you're done editing, rebuild the
static bundle so the backend can serve it directly again:

```powershell
cd frontend
npm run build
```

### Stopping the services

Press `Ctrl+C` in each terminal running a service.

## Web UI: Knowledge Graph Explorer

Beyond the command-line scripts below, this project also includes a web application
(`backend/` FastAPI + `frontend/` React/Vite) with three panels:

- **Graph Explorer** — an interactive, force-directed visualization of the whole
  knowledge graph (vis-network), color-coded by entity type.
- **SPARQL Console** — a lightweight query editor with the 5 business-use-case
  queries preloaded, plus a results table / Turtle viewer.
- **AI Assistant** — ask questions in plain English; an open-source LLM (served via
  [Groq](https://console.groq.com), free tier, no credit card required) translates
  the question into SPARQL, runs it against Stardog, answers in natural language,
  and renders the relevant nodes in the Graph Explorer.

### Running it

See the [**How to Run This App**](#-how-to-run-this-app-backend--frontend)
section at the top of this README for the exact commands. In short: **you
only need Python** to run the app day-to-day (Node.js is only required if you
want to modify the frontend source and rebuild it).

Before starting the backend for the first time, get a free Groq API key at
https://console.groq.com/keys (no credit card needed). Store it locally **and**
on GitHub (see below). Do not commit `.env`.

### Store the Groq API key on GitHub

This is the place GitHub uses to talk to the open-source LLM. The name must be
exactly `GROQ_API_KEY` so `config.py` can read it.

1. Open the repo: https://github.com/sharad272/StarDog
2. Go to **Settings → Secrets and variables → Actions**
   (direct link: https://github.com/sharad272/StarDog/settings/secrets/actions)
3. Click **New repository secret**
4. **Name:** `GROQ_API_KEY`
5. **Secret:** paste the same `gsk_...` value from your local `.env`
6. Click **Add secret**

That does **not** change `git clone`. A laptop still needs a local `.env`. The
secret is injected only when GitHub runs the app (Actions, or Codespaces).

**Confirm GitHub can reach Groq:** after pushing this repo, open **Actions →
LLM check → Run workflow**. The job sets `GROQ_API_KEY` from the secret and
calls Groq.

**Optional — run the web app inside GitHub:** add the **same** secret under
**Settings → Secrets and variables → Codespaces**, then **Code → Codespaces →
Create codespace**. Codespaces injects `GROQ_API_KEY` as an environment
variable, so the AI Assistant works without a `.env` file.

Local `.env` (laptop / demo machine):
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
Prefer xAI's Grok instead? It's a paid API (billed per token); get a key at
https://console.x.ai/ and set these 3 vars in `.env` instead (see
`config.py` comments for more provider options):
```
LLM_BASE_URL=https://api.x.ai/v1
LLM_API_KEY=xai-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
LLM_MODEL=grok-4.6
```

Stardog Cloud credentials are already configured in `config.py`; no local Stardog
server or WSL is required.

#### Sharing this project as a zip / on another machine

This whole project (scripts + web app) only needs **Python 3.9+** to run on a
new machine - it works on Windows, macOS, and Linux identically, with no
hardcoded file paths. To hand it to a teammate or a client:

1. **Exclude these before zipping** (safe to delete, or just don't include them):
   - `.venv/` / `venv/` (recipient creates their own)
   - `__pycache__/` folders
   - `.env` (see security note below)
   - `frontend/node_modules/` (only needed if they'll edit the frontend)
2. **Keep `frontend/dist/`** in the zip - that's the pre-built app, and it's
   what lets the recipient skip installing Node.js entirely.
3. The recipient just runs:
   ```bash
   pip install -r requirements.txt
   copy .env.example .env   # then fill in their own GROQ_API_KEY
   uvicorn backend.main:app --port 8000
   ```

**⚠️ Security note:** `config.py` currently has the real Stardog Cloud
credentials hardcoded (not read from `.env`), so anyone who receives this
codebase - zipped or otherwise - gets live access to the same Stardog Cloud
database. That's convenient for an internal demo (everyone shares one
dataset, zero setup), but if you're sending this to an external client or
anyone outside the team, ask if you'd like those credentials moved into
`.env` instead (same pattern as `GROQ_API_KEY`) so they aren't baked into
every copy of the code.

## Project Overview

This project implements a knowledge graph using StarDog to model and query relationships between Dell IT assets including servers, applications, databases, networks, and owners.

## Entities

- **Dell Server**: Physical/virtual Dell servers
- **Dell Application**: Applications running in the infrastructure
- **Owner**: Persons or departments responsible for assets
- **Dell Database**: Databases used by applications
- **Dell Network**: Network infrastructure components

## Relationships

- Owner → owns → Dell Application
- Dell Application → runsOn → Dell Server
- Dell Application → uses → Dell Database
- Dell Server → connectedTo → Dell Network
- Dell Database → hostedOn → Dell Server

## Business Use Cases

1. Which applications are running on a Dell server?
2. Who owns a specific Dell asset?
3. Which databases are hosted on Dell servers?
4. What applications are impacted if a Dell server fails?
5. Which Dell assets are connected to a specific network?

## Prerequisites

- StarDog Server (download from https://www.stardog.com/)
- Python 3.8+
- StarDog Python client library

## Setup Instructions

### 1. Install StarDog Server

- Download StarDog from https://www.stardog.com/download
- Extract and start the StarDog server
- Default endpoint: http://localhost:5820
- Default credentials: admin/admin

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure StarDog Connection

Edit `config.py` to match your StarDog setup:
- `STARDOG_ENDPOINT`: Your StarDog server URL
- `STARDOG_USERNAME`: Your StarDog username
- `STARDOG_PASSWORD`: Your StarDog password
- `STARDOG_DB_NAME`: Name for the knowledge graph database

### 4. Set Up the Database

```bash
python scripts/setup_stardog.py
```

This will:
- Create a new StarDog database
- Load the ontology schema
- Configure database options

### 5. Load Sample Data

```bash
python scripts/load_data.py
```

This will load sample IT asset data including:
- 4 Dell servers
- 5 applications
- 4 owners
- 5 databases
- 3 networks
- All relationships between them

### 6. Run Query Examples

```bash
python scripts/query_examples.py
```

This will execute all business use case queries and display results.

## Project Structure

```
POC_StarDog/
├── README.md
├── requirements.txt
├── config.py
├── ontology/
│   └── dell_assets.ttl
├── data/
│   └── sample_data.ttl
├── scripts/
│   ├── setup_stardog.py
│   ├── load_data.py
│   └── query_examples.py
└── queries/
    └── use_case_queries.rq
```

## Key Features Demonstrated

- **Ontology Modeling**: RDF/OWL schema for IT asset relationships
- **Data Loading**: Bulk import of asset data into StarDog
- **SPARQL Queries**: Complex graph queries for business insights
- **Python Integration**: Programmatic access to StarDog features
- **Graph Traversal**: Relationship-based queries across the knowledge graph

## StarDog Skills Demonstrated

This POC showcases the following StarDog capabilities:

1. **Database Creation and Management**: Creating and configuring StarDog databases programmatically
2. **RDF Data Modeling**: Using Turtle (.ttl) format for ontology and data
3. **OWL Ontology Design**: Defining classes, object properties, and data properties
4. **Data Ingestion**: Loading RDF data into the knowledge graph
5. **SPARQL Querying**: Executing SELECT queries with filters, unions, and optional patterns
6. **Graph Traversal**: Navigating relationships across multiple entity types
7. **Python Client Integration**: Using the stardog-python library for all operations

## Understanding the Data Model

### Ontology Structure (`ontology/dell_assets.ttl`)

The ontology defines:
- **Classes**: DellServer, DellApplication, Owner, DellDatabase, DellNetwork
- **Object Properties**: owns, runsOn, uses, connectedTo, hostedOn
- **Data Properties**: serverId, serverModel, applicationName, ownerName, etc.

### Sample Data (`data/sample_data.ttl`)

Contains realistic test data:
- Servers with models like "Dell PowerEdge R740"
- Applications like "Enterprise Resource Planning"
- Owners from different departments (IT, Finance, HR, Sales)
- Databases of different types (Oracle, MySQL, PostgreSQL, SQL Server)
- Networks with subnet configurations

## Customizing the POC

### Adding New Data

1. Edit `data/sample_data.ttl` to add new entities and relationships
2. Run `python scripts/load_data.py --clear` to clear existing data
3. Run `python scripts/load_data.py` to load updated data

### Creating Custom Queries

1. Add new SPARQL queries to `queries/use_case_queries.rq`
2. Or create new query functions in `scripts/query_examples.py`
3. Use the existing query patterns as templates

### Modifying the Schema

1. Update `ontology/dell_assets.ttl` to add new classes or properties
2. Drop and recreate the database: `python scripts/setup_stardog.py`
3. Reload data and test queries

## Troubleshooting

### Connection Issues
- Ensure StarDog server is running
- Check firewall settings for port 5820
- Verify credentials in `config.py`

### Database Already Exists
- The setup script will ask if you want to drop and recreate
- Or manually delete the database via StarDog Studio

### Query Returns No Results
- Verify data was loaded successfully
- Check that entity IDs in queries match those in the data
- Use the asset inventory query to see what data exists

## Learning Resources

- StarDog Documentation: https://docs.stardog.com/
- SPARQL Query Language: https://www.w3.org/TR/sparql11-query/
- RDF/OWL Primer: https://www.w3.org/TR/owl2-primer/
- Turtle Format: https://www.w3.org/TR/turtle/

## License

POC Project - For demonstration purposes only
