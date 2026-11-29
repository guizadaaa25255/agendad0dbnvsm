import os
import asyncio
from datetime import datetime
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import (
    APP_TIMEZONE,
    TIMEZONE_STR,
    UPLOAD_DIR,
    BASE_DIR
)
from app.database import init_db
from app.scheduler import scheduler, reload_pending_jobs
from app.routes import auth, stories, logs, ai, fonts


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ciclo de vida da aplicação: inicializa banco, agenda tarefas e desliga com segurança."""
    # 1. Cria as tabelas do banco de dados caso não existam
    init_db()

    # 2. Inicia o APScheduler
    scheduler.start()

    # 3. Recarrega agendamentos pendentes do banco
    reload_pending_jobs()

    yield

    # Encerramento gracioso do agendador
    if scheduler.running:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title="Telegram Story Scheduler",
    description="Sistema automatizado de agendamento e publicação de Stories no Telegram via MTProto",
    version="1.0.0",
    lifespan=lifespan
)

# Configuração de CORS para permitir requisições locais fluidas
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": f"Erro interno no servidor ({type(exc).__name__}): {str(exc)[:220]}"}
    )

# Inclusão dos roteadores da API
app.include_router(auth.router)
app.include_router(stories.router)
app.include_router(logs.router)
app.include_router(ai.router)
app.include_router(fonts.router)

# Diretórios estáticos e de mídia
STATIC_DIR = BASE_DIR / "app" / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/media/{filename}")
def serve_media(filename: str):
    """Serve mídia do disco ou restaura automaticamente do banco caso o disco da nuvem reinicie."""
    safe_name = Path(filename).name
    file_path = UPLOAD_DIR / safe_name

    if not file_path.exists():
        from app.database import SessionLocal
        from app.models import ScheduledStory
        db = SessionLocal()
        try:
            story = (
                db.query(ScheduledStory)
                .filter(ScheduledStory.media_path.endswith(safe_name))
                .first()
            )
            if story and story.media_data:
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_bytes(story.media_data)
        finally:
            db.close()

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Mídia não encontrada.")
    return FileResponse(str(file_path))


@app.api_route("/api/health", methods=["GET", "HEAD"])
def health_check():
    """Endpoint de verificação de integridade e hora atual no fuso de Fortaleza."""
    from sqlalchemy import text
    from app.database import SessionLocal

    now_fortaleza = datetime.now(APP_TIMEZONE)
    db_ok = True
    db_error = None
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        db_ok = False
        db_error = f"{type(exc).__name__}: {str(exc)[:180]}"
    finally:
        db.close()

    return {
        "status": "healthy" if db_ok else "degraded",
        "timezone": TIMEZONE_STR,
        "current_time": now_fortaleza.strftime("%Y-%m-%d %H:%M:%S"),
        "scheduler_running": scheduler.running,
        "db_ok": db_ok,
        "db_error": db_error,
    }


@app.websocket("/ws/admin")
async def dummy_ws_admin(websocket: WebSocket):
    """Trata conexões WebSocket de abas secundárias sem derrubar a aplicação."""
    try:
        await websocket.accept()
        while True:
            await websocket.receive_text()
    except (WebSocketDisconnect, Exception):
        pass


@app.get("/ws/admin")
def dummy_get_admin():
    return {"status": "ok"}


@app.get("/")
def serve_index():
    """Serve a aplicação web frontend."""
    index_path = STATIC_DIR / "index.html"
    return FileResponse(str(index_path))


if __name__ == "__main__":
    import uvicorn
    from app.config import HOST, PORT
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
