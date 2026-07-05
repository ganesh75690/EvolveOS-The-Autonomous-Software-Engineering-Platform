# EvolveOS

EvolveOS is an autonomous software engineering platform for analyzing repositories, building code digital twins, forecasting technical debt, simulating architecture changes, and generating explainable recommendations.

## Monorepo Layout

- `apps/api` - FastAPI backend and analysis engine
- `apps/web` - Next.js dashboard for repository intelligence

## Current Capabilities

- Repository scanning for Python, TypeScript, JavaScript, Markdown, JSON, YAML, and TOML sources
- Static analysis for dependency structure, complexity, documentation, and security signals
- Code digital twin graph generation
- Technical debt scoring and forecast generation
- Scenario simulation and architecture debate summaries
- Explainable recommendation output with confidence, impact, and rollback guidance

## Prerequisites

- Python 3.11+
- Node.js 18+
- pnpm 9.15.0+

## Setup

### Backend Setup

```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate  # On Windows
pip install -e .
cp .env.example .env  # Configure as needed
```

### Frontend Setup

```bash
cd apps/web
pnpm install
cp .env.example .env.local  # Configure as needed
```

## Development

### Start Backend

```bash
cd apps/api
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at http://localhost:8000
API documentation: http://localhost:8000/docs

### Start Frontend

```bash
cd apps/web
pnpm dev
```

The dashboard will be available at http://localhost:3000

## Usage

1. Start both the backend and frontend servers
2. Navigate to http://localhost:3000
3. Enter a local repository path (e.g., `C:\Users\you\projects\my-repo`)
4. Click "Run analysis" to generate a comprehensive repository report

## Technology Stack

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy
- NetworkX (graph analysis)
- AST-based static analysis

### Frontend
- Next.js 15
- React 19
- TypeScript
- TailwindCSS
- Lucide icons
