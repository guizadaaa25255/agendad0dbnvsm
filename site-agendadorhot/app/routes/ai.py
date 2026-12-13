import json
import random
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.ai_caption import (
    generate_story_captions,
    get_or_create_training_config,
    save_training_config,
    resolve_gemini_api_key,
    test_gemini_api_key,
    analyze_media_and_generate_caption,
)
from app.routes.fonts import format_text, FormatFontRequest, _load_fonts

router = APIRouter(prefix="/api/ai", tags=["Inteligência Artificial"])


class GenerateCaptionRequest(BaseModel):
    topic: Optional[str] = Field("", description="Assunto da foto ou vídeo (ex: praia, treino, novidade)")
    tone: Optional[str] = Field("academia", description="academia, praia_piscina, interacao_pv, selfie_beleza, relax_casa, sair_rolê, dia_semana")
    use_emojis: bool = Field(True, description="Incluir emojis na legenda")
    use_hashtags: bool = Field(False, description="Incluir hashtags")
    include_cta: bool = Field(True, description="Incluir pergunta ou chamada para interação")
    scheduled_time: Optional[str] = Field(None, description="Data/hora agendada para capturar o dia correto da semana")


class GenerateCaptionResponse(BaseModel):
    captions: List[str]


class AITrainingResponse(BaseModel):
    has_api_key: bool
    persona_prompt: str
    examples_text: str
    forbidden_words: str
    auto_3d_title: bool
    preferred_3d_font: str


class AITrainingUpdateRequest(BaseModel):
    gemini_api_key: Optional[str] = None
    persona_prompt: Optional[str] = None
    examples_text: Optional[str] = None
    forbidden_words: Optional[str] = None
    auto_3d_title: Optional[bool] = None
    preferred_3d_font: Optional[str] = None


class TestKeyRequest(BaseModel):
    gemini_api_key: Optional[str] = None


@router.post("/generate-captions", response_model=GenerateCaptionResponse)
def generate_captions(payload: GenerateCaptionRequest):
    """Gera 3 opções criativas e naturais de legendas com o dia da semana REAL."""
    captions = generate_story_captions(
        topic=payload.topic,
        tone=payload.tone,
        use_emojis=payload.use_emojis,
        use_hashtags=payload.use_hashtags,
        include_cta=payload.include_cta,
        scheduled_time=payload.scheduled_time
    )
    return GenerateCaptionResponse(captions=captions)


@router.get("/training", response_model=AITrainingResponse)
def get_training(db: Session = Depends(get_db)):
    """Retorna as regras de treinamento da IA sem expor a chave secreta."""
    cfg = get_or_create_training_config(db)
    key = resolve_gemini_api_key(db)
    return AITrainingResponse(
        has_api_key=bool(key),
        persona_prompt=cfg.persona_prompt,
        examples_text=cfg.examples_text,
        forbidden_words=cfg.forbidden_words,
        auto_3d_title=bool(cfg.auto_3d_title),
        preferred_3d_font=cfg.preferred_3d_font or "auto",
    )


@router.put("/training", response_model=AITrainingResponse)
def update_training(payload: AITrainingUpdateRequest, db: Session = Depends(get_db)):
    """Salva as regras de treinamento da IA e opcionalmente atualiza a chave do Gemini."""
    cfg = save_training_config(db, payload.model_dump())
    key = resolve_gemini_api_key(db)
    return AITrainingResponse(
        has_api_key=bool(key),
        persona_prompt=cfg.persona_prompt,
        examples_text=cfg.examples_text,
        forbidden_words=cfg.forbidden_words,
        auto_3d_title=bool(cfg.auto_3d_title),
        preferred_3d_font=cfg.preferred_3d_font or "auto",
    )


@router.post("/test-key")
def test_key(payload: TestKeyRequest, db: Session = Depends(get_db)):
    """Testa a chave informada ou a chave salva no servidor."""
    key = (payload.gemini_api_key or "").strip() or resolve_gemini_api_key(db)
    return test_gemini_api_key(key)


@router.post("/analyze-media")
async def analyze_media(
    file: UploadFile = File(...),
    scheduled_time: Optional[str] = Form(None),
    recent_captions: Optional[str] = Form(None),
    filename_hint: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    Analisa visualmente uma foto (ou frame de vídeo) com o Gemini Vision
    aplicando o treinamento personalizado e retorna legenda + título 3D formatado.
    """
    image_bytes = await file.read()
    mime_type = file.content_type or "image/jpeg"

    recent_list: List[str] = []
    if recent_captions:
        try:
            parsed_recent = json.loads(recent_captions)
            if isinstance(parsed_recent, list):
                recent_list = [str(x) for x in parsed_recent if x]
        except Exception:
            pass

    cfg = get_or_create_training_config(db)
    api_key = resolve_gemini_api_key(db)

    result = analyze_media_and_generate_caption(
        image_bytes=image_bytes,
        mime_type=mime_type,
        scheduled_time_str=scheduled_time,
        recent_captions=recent_list,
        persona_prompt=cfg.persona_prompt,
        examples_text=cfg.examples_text,
        forbidden_words=cfg.forbidden_words,
        auto_3d_title=bool(cfg.auto_3d_title),
        api_key=api_key,
        filename_hint=filename_hint or file.filename,
    )

    title_3d = result.get("title_3d") or ""
    title_3d_html = ""
    font_used = ""
    if title_3d and cfg.auto_3d_title:
        fonts = _load_fonts()
        if fonts:
            pref = cfg.preferred_3d_font or "auto"
            if pref == "auto" or pref not in fonts:
                font_used = random.choice(list(fonts.keys()))
            else:
                font_used = pref
            formatted = format_text(FormatFontRequest(text=title_3d, font=font_used, spaced=True))
            title_3d_html = formatted.get("html", "")

    return {
        "caption": result["caption"],
        "title_3d": title_3d,
        "title_3d_html": title_3d_html,
        "font_used": font_used,
        "detected_scene": result.get("detected_scene", ""),
        "provider": result.get("provider", "unknown"),
    }
