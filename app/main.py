from pathlib import Path
from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.responses import HTMLResponse
from starlette.middleware.cors import CORSMiddleware
from app.interface.api.controllers.main_controllers import router as api_router
from app.core.exceptions import LLMConfigurationError
app = FastAPI(
    title="Mail Processing",
    description="Kosmo Mail Processing Service",
    version="1.0.0",
)

origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix='/api')


@app.exception_handler(LLMConfigurationError)
async def llm_configuration_error_handler(request: Request, exc: LLMConfigurationError):
    return JSONResponse(
        status_code=503,
        content={
            "detail": str(exc) or "LLM provider unavailable due to configuration error."
        },
    )

@app.get("/")
async def root():
    return {"message": "Mail Processing API is running"}


@app.get("/part1.html", response_class=HTMLResponse)
@app.get("/tests/part1_assistant_ui.html", response_class=HTMLResponse)
async def part1_assistant_ui():
    """Sert la page de test Part1 (4 features : mails, vector, PJ, contacts)."""
    path = Path(__file__).resolve().parent.parent / "tests" / "part1_assistant_ui.html"
    if not path.exists():
        return HTMLResponse(content="<p>part1_assistant_ui.html introuvable.</p>", status_code=404)
    return HTMLResponse(content=path.read_text(encoding="utf-8"))