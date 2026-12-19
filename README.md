
# CineCrew Lanka

An AI-powered film and teledrama production management and talent discovery platform designed for the Sri Lankan film industry.

## Project Overview

CineCrew Lanka aims to connect directors, producers, actors, actresses, service providers, location owners and sponsors through a centralized digital platform.

The platform supports production management, talent discovery, casting recommendations, bookings and communication.

## Technology Stack

### Frontend
- Angular
- TypeScript
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- MySQL
- Alembic

### AI and Machine Learning
- Ollama
- Llama 3.2 3B
- nomic-embed-text
- ChromaDB
- Retrieval-Augmented Generation (RAG)

## Repository Structure

## Repository Structure

```text
CineCrew-Lanka/
├── Documents/                  # Mandatory submission documents (Proposal, WBS, SRS, ER Diagram, API Docs)
├── ai/
│   └── casting-assistant/      # Ollama + RAG AI Casting Assistant
├── backend/
│   ├── alembic/                # Database migrations
│   ├── app/                    # FastAPI application source code
│   ├── tests/                  # Backend unit tests
│   ├── requirements.txt        # Python dependencies
│   └── README.md               # Backend setup & run instructions
├── database/
│   ├── seed_data/
│   └── documentation/
├── docs/                       # Module READMEs & workflow docs (e.g., Production_Module_README.md)
├── frontend/
│   └── cinecrew-frontend/      # Angular frontend application
├── tests/
│   ├── integration/
│   └── system/
├── .gitignore
└── README.md
```

## Development Setup

### Frontend

Navigate to the frontend application:

```bash
cd frontend/cinecrew-frontend
```

Install dependencies:

```bash
npm install
```

Start the Angular development server:

```bash
ng serve
```

Open the URL printed by Angular. By default, this is http://localhost:4200/.
If port 4200 is already in use, start the server with `ng serve --port 4201`
and open http://localhost:4201/.

### Backend

The FastAPI backend setup instructions will be added when the shared backend configuration is finalized.

## Documentation

Project documentation is maintained in the `docs/` directory.

## Team Development

The project uses Git feature branches and pull requests for collaborative development.

- `main` – Stable project version.
- `develop` – Shared integration branch.
- `feature/*` – Individual development branches.

## Project Status

Initial repository and application structure setup.
