# AutoFlowAI backend

## Setup

From the `backend` directory, activate the virtual environment and install the dependencies:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirement.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Check `http://127.0.0.1:8000/health` for the service health response and `http://127.0.0.1:8000/docs` for the interactive API documentation.
