# MLP Web Server

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Edit `.env` with your MongoDB connection string.

## Run

```bash
uvicorn main:app --reload
```

Or directly:

```bash
python main.py
```

The server starts at `http://0.0.0.0:8000`. Docs at `http://0.0.0.0:8000/docs`.
