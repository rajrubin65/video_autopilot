# Development & Operations Guide

## Requirements
- Python 3.11+
- Node.js 18+ (tested on Node v24)
- FFmpeg 9.0+ in system PATH
- uv (ultra-fast Python package installer)

## Directory Structure
```
VideoAgent/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # REST endpoints
│   │   ├── core/               # Configuration, logging, database WAL
│   │   ├── models/             # SQLAlchemy 2.x models (24 entities)
│   │   ├── schemas/            # Pydantic v2 schemas
│   │   └── services/           # Trend, Script, Video, Media, AI Gateway
│   └── tests/                  # Pytest unit & pipeline integration tests
├── frontend/
│   ├── src/
│   │   ├── components/         # YouTube Studio header, sidebar, cards
│   │   ├── pages/              # 13 studio pages
│   │   ├── services/           # API client
│   │   └── store/              # Zustand state store
├── storage/                    # File media, uploads, and exported master videos
└── docs/                       # Project architecture and technical specs
```

## Running the Application

### Backend
```powershell
# From project root:
.\backend\.venv\Scripts\python.exe backend/main.py

# Or if inside the backend/ directory:
cd backend
python main.py
```

### Frontend
```powershell
cd frontend
npm.cmd run dev
```

### Running Test Suite
```powershell
$env:PYTHONPATH="backend"
.\backend\.venv\Scripts\pytest.exe backend/tests/ -v
```
