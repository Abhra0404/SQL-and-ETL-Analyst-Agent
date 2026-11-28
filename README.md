# SQL-and-ETL-Analyst-Agent

A Python-based assistant for querying PostgreSQL and running API and file
ETL workflows through a Streamlit chat interface. LangGraph routes each
request to the relevant SQL or ETL workflow, powered by Groq.

> **Project status:** This repository is a development/demo application. Review
> the security and operational limitations below before exposing it to users or
> production data.

## Capabilities

- Routes natural-language requests to SQL or ETL workflows.
- Generates PostgreSQL queries using database schema context and summarizes
  their results.
- Checks generated SQL with an LLM-based safety step before execution.
- Extracts JSON API responses to CSV, JSON Lines, or Parquet files.
- Generates Pandas transformations for CSV, JSON Lines, and Parquet inputs.
- Provides a Streamlit chat interface and a command-line demo entry point.

## Architecture

```mermaid
flowchart TD
    User([User]) --> UI[Streamlit UI<br/>app.py]
    UI --> Router["Request Router<br/>LangGraph + Groq<br/>Structured output"]

    Router -->|SQL request| SQL[SQL Analyst]
    Router -->|ETL request| ETL[ETL Analyst]

    SQL --> Schema[Load PostgreSQL schema context]
    Schema --> Generate[Generate and review SQL]
    Generate --> Database[(PostgreSQL)]
    Database --> SQLAnswer[Summarize query results]

    ETL --> Extract[API extraction tool]
    ETL --> Transform[Pandas transformation tool]
    Extract --> Files[(CSV / JSON Lines / Parquet)]
    Transform --> Files

    SQLAnswer --> Response[User-facing response]
    Files --> Response
    Response --> UI
```

The router and ETL workflow use Groq's `openai/gpt-oss-20b` model. SQL query
generation and review use the configured low/medium Groq tier; the high tier
uses `openai/gpt-oss-120b`. Model selection is defined in
[`utils/llm_pick.py`](./utils/llm_pick.py).

## Requirements

- Python 3.12 or later
- [`uv`](https://docs.astral.sh/uv/) for dependency and environment management
- A Groq API key
- PostgreSQL for SQL requests

## Quick start

Run these commands from the project root:

```bash
uv sync
cp .env.example .env
```

Edit `.env` and provide a valid `GROQ_API_KEY` and the connection settings for
your PostgreSQL instance. See [Configuration](#configuration).

### Load the sample database

Start PostgreSQL and make sure the database specified in `.env` exists. Load
the sample tables from the CSV files with:

```bash
uv run python feed_db.py
```

> **Destructive operation:** `feed_db.py` truncates the `ratings`, `payments`,
> `rides`, `vehicles`, and `users` tables before loading the CSV files. Run it
> only against a database where replacing those table contents is acceptable.

### Start the chat interface

```bash
uv run streamlit run app.py
```

Open the local address printed by Streamlit. The interface displays the
conversation and provides a button to clear it.

### Run the command-line demo

```bash
uv run python main.py
```

`main.py` currently sends a fixed example API-extraction request. Use the
Streamlit app to enter your own requests.

## Configuration

Create `.env` in the project root. Keep real credentials out of source control;
`.env` is listed in `.gitignore`.

```dotenv
GROQ_API_KEY=your_groq_api_key

host=localhost
port=5432
database=postgres
user=postgres
password=your_postgres_password
```

The SQL workflow requires all PostgreSQL settings. ETL requests require the
Groq key; PostgreSQL is not needed for API extraction or file transformations.

## Using the application

Submit one request at a time in the Streamlit chat. The router classifies each
request and dispatches it to the relevant workflow. The current app displays
prior turns, but each agent invocation receives only the latest submitted
request; it does not yet use earlier turns as model context.

### SQL workflow

The SQL analyst gathers schema context, generates a query, asks an LLM to judge
whether it is safe, and then executes queries that pass that check. Results are
summarized in natural language.

### ETL workflow

For extraction, provide an API URL, output folder, and format. The extractor
writes `extracted_data.<format>` under the project root and currently expects
the API response to contain a `results` array.

For transformations, provide an existing input file, the desired operation,
output folder, and output format. Supported file formats are CSV, JSON Lines,
and Parquet.

## Sample requests

### SQL

- “How many users are there in each user type?”
- “Which payment methods are used most often?”
- “What is the average fare for each ride status?”
- “Show the 10 most recent completed rides.”
- “Which drivers have completed the most rides?”

### ETL

- “Fetch `https://pokeapi.co/api/v2/pokemon?limit=20` and save it as CSV in
  `data/extract`.”
- “Fetch `https://pokeapi.co/api/v2/pokemon?limit=20` and save it as JSON in
  `data/extract`.”
- “Transform `data/extract/extracted_data.csv` to keep only Pokémon names and
  save the result as CSV in `data/transform`.”
- “Convert `data/extract/extracted_data.csv` to Parquet in `data/transform`.”

## Project structure

```text
.
├── agents/
│   ├── data_agent.py       # Main request router
│   ├── etl_analyst.py      # Extraction and transformation workflow
│   └── sql_analyst.py      # Natural-language SQL workflow
├── data/
│   ├── extract/            # Extracted data
│   ├── transform/          # Transformed data
│   └── *.csv               # Sample datasets
├── Models/
│   └── schema.py           # LangGraph/Pydantic state schemas
├── utils/
│   ├── database.py         # PostgreSQL access and schema inspection
│   ├── etl_tools.py        # API and file-processing operations
│   └── llm_pick.py         # Groq model selection
├── app.py                  # Streamlit interface
├── feed_db.py              # Database schema and CSV loader
├── main.py                 # Fixed-request command-line demo
├── pyproject.toml          # Project metadata and dependencies
├── requirements.txt        # Pinned dependency export
└── uv.lock                 # Locked dependency resolution
```

## Security and production considerations

This application should not be treated as production-hardened in its current
form:

- The SQL safety decision is made by an LLM, not by a deterministic SQL
  allowlist or database permission boundary. Configure PostgreSQL with a
  dedicated least-privilege, read-only role for agent queries.
- The transformation workflow executes model-generated Python with `exec`.
  This is not a sandbox. Do not run transformations from untrusted users or
  against sensitive systems without replacing it with an isolated execution
  environment and strict input/output controls.
- API extraction currently has no explicit request timeout or authentication
  configuration. Add appropriate timeouts, endpoint restrictions, and
  credential handling before using it with untrusted URLs.
- The Streamlit app has no authentication or authorization layer. Do not
  expose it publicly without adding access controls and deployment-specific
  secret management.
- The chat transcript is not yet passed back to the agent as conversation
  context.

Before production deployment, add automated tests, structured logging,
error handling and monitoring, authentication, rate limiting, and operational
controls appropriate to the data and users.

## Troubleshooting

| Symptom | Checks |
| --- | --- |
| Groq authentication error | Confirm `GROQ_API_KEY` is valid and `.env` is in the project root. |
| PostgreSQL connection refused | Confirm PostgreSQL is running and `host` and `port` are correct. |
| Database authentication or missing database | Check `user`, `password`, and `database` in `.env`; create the database if needed. |
| SQL table not found | Load the sample tables with `uv run python feed_db.py` after verifying the target database. |
| ETL asks for more details | Include the API URL or input path, output folder, and output format. |
| Unsupported API response | The current extractor expects JSON with a top-level `results` array. |

