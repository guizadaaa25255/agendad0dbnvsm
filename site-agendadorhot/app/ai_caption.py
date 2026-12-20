import os
import random
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import List, Optional

TIMEZONE = ZoneInfo("America/Fortaleza")

DIAS_CONFIG = {
    0: {"nome": "segunda", "nome_completo": "segunda-feira", "giria": "segundou"},
    1: {"nome": "terça", "nome_completo": "terça-feira", "giria": "terçou"},
    2: {"nome": "quarta", "nome_completo": "quarta-feira", "giria": "quartou"},
    3: {"nome": "quinta", "nome_completo": "quinta-feira", "giria": "quintou"},
    4: {"nome": "sexta", "nome_completo": "sexta-feira", "giria": "sextou"},
    5: {"nome": "sábado", "nome_completo": "sábado", "giria": "sabadão"},
    6: {"nome": "domingo", "nome_completo": "domingo", "giria": "domingou"},
}


def get_current_day_info(scheduled_time_str: Optional[str] = None):
    """
    Pega o dia da semana e o período do dia (manhã/tarde/noite) no fuso de Fortaleza,
    respeitando a linha do tempo real ou a data agendada.
    """
    now = datetime.now(TIMEZONE)
    if scheduled_time_str:
        try:
            clean_str = scheduled_time_str.replace("Z", "").replace(" ", "T")
            dt = datetime.fromisoformat(clean_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TIMEZONE)
            now = dt
        except Exception:
            pass

    hour = now.hour
    if 5 <= hour < 12:
        periodo = "manha"
        periodo_nome = "manhã"
        saudacao = "Bom dia"
        saudacao_casual = "Boom dia"
        saudacao_alta = "BOM DIA"
    elif 12 <= hour < 18:
        periodo = "tarde"
        periodo_nome = "tarde"
        saudacao = "Boa tarde"
        saudacao_casual = "Boaa tarde"
        saudacao_alta = "BOA TARDE"
    else:
        periodo = "noite"
        periodo_nome = "noite"
        saudacao = "Boa noite"
        saudacao_casual = "Boaa noite"
        saudacao_alta = "BOA NOITE"

    day_idx = now.weekday()
    base = DIAS_CONFIG.get(day_idx, DIAS_CONFIG[0])

    return {
        "nome": base["nome"],
        "nome_completo": base["nome_completo"],
        "giria": base["giria"],
        "periodo": periodo,
        "periodo_nome": periodo_nome,
        "saudacao": saudacao,
        "saudacao_casual": saudacao_casual,
        "saudacao_alta": saudacao_alta,
        "now": now
    }


def get_context_templates(day_info):
    dia_nome = day_info["nome"]
    dia_giria = day_info["giria"]
    dia_completo = day_info["nome_completo"]
    saudacao = day_info["saudacao"]
    saudacao_casual = day_info["saudacao_casual"]
    saudacao_alta = day_info["saudacao_alta"]
    periodo = day_info["periodo"]

    # Frases do dia da semana calibradas dinamicamente com o período real:
    if dia_nome == "domingo":
        dia_semana_frases = [
            f"{saudacao} 💗 Final de Domingo é minha felicidade indo embora 😂😅" if periodo == "noite" else f"{saudacao_casual} mores, domingão delícia! 🌞✨",
            "Domingou bem tranquilinha hj! ✨📍",
            "Deitadinha hoje RS bem tranquilinha domingo 😴🤍",
            "Domingão de paz e preguiça né rs ☕🛋️",
            f"Aproveitando o finzinho do fim de semana né mores 🥰✨" if periodo == "noite" else "Aproveitando esse domingão lindo né mores 🥰✨"
        ]
    elif dia_nome == "sexta":
        dia_semana_frases = [
            f"{saudacao_casual} mores, sextou né 😘🙈",
            "Sextouu com S de saudade de sair né kkkk 🍸✨",
            "Sextinha chegou do jeito que eu amo! 💃💋",
            f"{saudacao_casual} né, hoje é aonde? Kkkk 😋🤗",
            f"Ótima {dia_completo}! 🥰 Pv liberado"
        ]
    else:
        dia_semana_frases = [
            f"{saudacao_casual} mores, {dia_giria} né 😘🙈",
            f"{dia_giria.capitalize()} por aqui com foco total! 💪✨",
            f"Ótima {dia_completo}! 🥰 Pv liberado",
            f"Começando a semana bem tranquilinha hj! 🌞📍" if (dia_nome == "segunda" and periodo == "manha") else f"{saudacao} por aqui bem tranquilinha hj! ✨📍",
            f"{dia_giria.capitalize()} braba mas o de hoje tá pago! 💪💋"
        ]

    return {
        "academia": [
            f"{saudacao}, O de hoje tá pago! 💪💋",
            f"{saudacao_casual}, Treininho leve de {dia_nome} neh 💪🤗",
            "O cárdio que eu queria hj nn era esse kkkk 🤔😂",
            "Cansadinha hoje, mas tem que ter persistência né rs 💪✨",
            f"{dia_giria.capitalize()} e o treino tá mais que pago! 🏋️‍♀️🔥",
            "Pagando o de hoje, quem já treinou aí? 🏃‍♀️💪",
            "Endorfina liberada com sucesso! 💦💋",
            "Mortinha com farofa mas tá pago! Kkkk 🥵💪",
            f"Aquele treininho pra fechar bem a {day_info['periodo_nome']}! 👊✨" if periodo == "noite" else "Aquele treininho pra começar bem o dia! 👊✨",
            "Firme no propósito né rs 💪💅"
        ],
        "praia_piscina": [
            "Dia de praia! 🏖✨🤭",
            "Piscininha hoje do jeito que eu gosto ☀️💦",
            f"Aproveitando essa {dia_nome} nesse solzão! 🌞👙",
            "Vitamina D em dia né mores 🌊✨",
            "Solzinho delícia por aqui hoje! ☀️🌴",
            "Dia de mar e paz no coração 🏖🐚💕",
            "Pegando aquela corzinha delícia! 👙☀️",
            "A vibe de hoje tá perfeita demais 🍹🌊"
        ],
        "relax_casa": [
            f"{saudacao_alta}! Bem tranquilinha hj! ✨📍",
            "Deitadinha hoje RS bem tranquilinha 😴🤍",
            f"Preguicinha boa de {dia_nome} né rs ☕🛋️",
            "Dia de descanso bem merecido! 🛌✨",
            "Mood de hoje: paz e sossego 🕯️🤍",
            "Ficando em casa quietinha hoje 🥰🎬",
            "Quartinho, cobertor e descanso... quer mais nada rs 🍿✨"
        ],
        "selfie_beleza": [
            "Tô me sentindo bonita hj KKK tbm acha? 😂💋😊",
            "Mais arrumadinha hj né rs 💕💅",
            "Aquele biscoitinho de leve pro feed de vocês 🍪🤭",
            "Gostei dessa foto, vai ter que aguentar rs 📸💋",
            f"Lookinho de {dia_nome}! O que acharam? 🥰✨",
            "Quem é essa garota ein kkkk 🙈✨",
            "Só pra registrar o momento 👗💋"
        ],
        "interacao_pv": [
            f"Ótima {dia_completo}! 🥰 Pv liberado",
            f"{saudacao}! 💕 PV LIBERADO",
            f"PV liberado nessa {dia_nome} mores, quem vem conversar? 🙈💬",
            "Tô no pv hoje ein... vem! 💌💋",
            "Respondendo vocês por aqui, manda uma mensagem! 💬✨",
            "Vem de pv puxar assunto comigo hoje 💕👇"
        ],
        "sair_rolê": [
            f"{saudacao_casual} né, {dia_nome} hoje e aonde? Kkkk 😋🤗",
            f"{saudacao_casual} mores, {dia_giria} né 😘🙈",
            f"{dia_giria.capitalize()} com estilo! Quem anima sair? 🍸✨",
            "Prontinha pra dar uma voltinha hoje 👠💃",
            "Partiu curtir né mores? 🥂✨"
        ],
        "dia_semana": dia_semana_frases
    }


KEYWORDS_MAP = {
    "academia": ["academia", "treino", "treininho", "gym", "cardio", "cárdio", "peso", "leg", "musculação", "suor", "fitness", "foco", "biceps", "gluteo", "perna"],
    "praia_piscina": ["praia", "mar", "sol", "piscina", "biquini", "biquíni", "marquinha", "areia", "verão", "bronze", "ferias", "água"],
    "relax_casa": ["cama", "deitada", "deitadinha", "casa", "preguiça", "sofa", "sofá", "tranquila", "tranquilinha", "filme", "descanso"],
    "selfie_beleza": ["rosto", "make", "maquiagem", "cabelo", "bonita", "linda", "look", "lookinho", "espelho", "selfie", "arrumada"],
    "interacao_pv": ["pv", "conversa", "chat", "direct", "pergunta", "falar", "liberado", "pvd"],
    "sair_rolê": ["festa", "balada", "rolê", "role", "bar", "chopp", "sexta", "sabado", "sabadão", "noite", "drinks", "sair"]
}


def detect_context_from_keywords(text: str) -> str:
    """Detecta o tema/contexto com base no texto ou tags informadas."""
    t = text.lower()
    for category, words in KEYWORDS_MAP.items():
        for w in words:
            if w in t:
                return category
    return "geral"


def analyze_image_heuristics(image_path: str) -> str:
    """
    Lê a imagem enviada para identificar se é academia, praia, casa ou selfie.
    """
    if not image_path or not os.path.exists(image_path):
        return "geral"

    try:
        from PIL import Image, ImageStat
        with Image.open(image_path) as img:
            img_rgb = img.convert("RGB")
            small = img_rgb.resize((50, 50))
            stat = ImageStat.Stat(small)
            r, g, b = stat.mean[:3]

            if b > r + 15 and b > g and (r + g + b) > 360:
                return "praia_piscina"

            if (r + g + b) < 220:
                return "academia"

            if r > b + 20:
                return "selfie_beleza"
    except Exception:
        pass

    return "geral"


def generate_story_captions(
    topic: Optional[str] = "",
    tone: Optional[str] = "academia",
    use_emojis: bool = True,
    use_hashtags: bool = False,
    include_cta: bool = True,
    image_path: Optional[str] = None,
    scheduled_time: Optional[str] = None
) -> List[str]:
    """
    Gera legendas calibradas com o dia da semana REAL e o período do dia REAL
    (Bom dia pela manhã, Boa tarde à tarde, Boa noite à noite).
    """
    day_info = get_current_day_info(scheduled_time)
    templates = get_context_templates(day_info)

    detected_cat = "geral"

    if topic and topic.strip():
        detected_cat = detect_context_from_keywords(topic)

    if detected_cat == "geral" and image_path:
        detected_cat = analyze_image_heuristics(image_path)

    if detected_cat == "geral":
        if tone in templates:
            detected_cat = tone
        elif tone == "lifestyle":
            detected_cat = "relax_casa"
        elif tone == "funny":
            detected_cat = "academia"
        else:
            detected_cat = "selfie_beleza"

    primary_pool = templates.get(detected_cat, templates["selfie_beleza"]).copy()
    random.shuffle(primary_pool)

    # Pool de dia da semana atual
    day_pool = templates["dia_semana"].copy()
    random.shuffle(day_pool)

    other_cats = [c for c in templates.keys() if c not in (detected_cat, "dia_semana")]
    random.shuffle(other_cats)
    sec_pool = templates[other_cats[0]].copy()
    random.shuffle(sec_pool)

    # Opção 1: contextual
    op1 = primary_pool[0] if len(primary_pool) > 0 else day_pool[0]
    # Opção 2: com o dia da semana real (ex: segunda, segundona)
    op2 = day_pool[0] if day_pool[0] != op1 else (day_pool[1] if len(day_pool) > 1 else primary_pool[1])
    # Opção 3: variação secundária
    op3 = sec_pool[0] if sec_pool[0] not in (op1, op2) else (primary_pool[2] if len(primary_pool) > 2 else "Tô me sentindo bonita hj KKK tbm acha? 😂💋😊")

    # Se a usuária digitou algo específico no tópico:
    if topic and topic.strip():
        clean_top = topic.strip()
        top_lower = clean_top.lower()
        if any(w in top_lower for w in ["trein", "acad", "perna", "gluteo", "braço", "costas", "cardio"]):
            op1 = f"{day_info['saudacao']}, {clean_top.lower()} pago! 💪💋"
        elif any(w in top_lower for w in ["praia", "mar", "sol", "piscina", "bronze"]):
            op1 = f"Dia de {clean_top.lower()}! 🏖✨🤭"
        elif any(w in top_lower for w in ["casa", "cama", "preguiça", "deitada"]):
            op1 = f"{clean_top.capitalize()} hoje RS bem tranquilinha 😴🤍"
        elif any(w in top_lower for w in ["pv", "direct", "conversa"]):
            op1 = f"Ótima {day_info['nome_completo']}! 🥰 Pv liberado"
        else:
            op1 = f"{day_info['saudacao_casual']} né, {clean_top.lower()} de {day_info['nome']}? Kkkk 😋🤗"

    raw_candidates = [op1, op2, op3]
    results = []
    seen = set()

    for c in raw_candidates:
        text = c.strip()
        if not use_emojis:
            text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
            text = re.sub(r'[✨🔥💬👀❤️💭☀️🌿☕💫🦋🌸🖤🌙⚡🌟📌💌🤡💸💅🙃🙋‍♂️💆‍♀️🔮💣⏳👇✍️🏖🤭🥰😂💋😊💪😋🌴🤍🌊👙🛋️🍿🎬👗🍪🏃‍♀️🥵👊]', '', text)
            text = " ".join(text.split())

        if use_hashtags:
            text += f" #{day_info['nome']}"

        if text not in seen:
            seen.add(text)
            results.append(text)

    while len(results) < 3:
        fallback = random.choice(day_pool)
        if fallback not in results:
            results.append(fallback)
        else:
            results.append(f"{fallback} ✨")

    return results[:3]


# ==========================================================================
# IA de Visão (Google Gemini Free Tier) + Treinamento Personalizado
# ==========================================================================
import base64
import json
import time
import requests
from app.config import GEMINI_API_KEY
from app.security import encrypt_session, decrypt_session

GEMINI_VISION_MODELS = [
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
]

DEFAULT_PERSONA_PROMPT = """Você escreve legendas curtas, naturais e espontâneas para Stories do Telegram de uma criadora brasileira, imitando 100% o estilo real e variado dela.

REGRAS DE OURO:
1. VARIE MUITO O ESTILO (NUNCA FIQUE REPETITIVA):
   Alterne naturalmente entre estes formatos reais dela:
   - Casual / humor do dia: "BOM DIA! Acordando agr rs", "Boa tardeee, soninhooo aff", "Boa tarde, tristinha mas fazer oque neh rs", "Boa noite! Indo dormir sozinha", "Boaaa noite. Jaja e a mimi 😇", "Deitadinhaaa! Cheia de t....", "Boom dia, acordando cedinho hj rsrs".
   - Só saudação curta (com ou sem emoji): "Bom diaa!", "Boa tarde!! 😌", "BOA TARDEE! 🥂😍", "Boa noite! 🌙😘✨", "Boa tarde meus amores! 💞".
   - Chamada / PV (variando a forma): "PRONTINHA PRA UMA CHAMADA! Rs", "VEM PV ON PRA CHAMADAS!", "Boaa noite, meu pv está liberado rs", "Boaa tarde, pv liberado", "Uma boa tarde pra todos! Pv está liberado se quiser chamar", "Tô te esperando no meu privado! 💋😇", "PV LIBERADO! 🟢 Estou Disponível Agora", "Boaa tarde, ME CHAMA VAI 🟢", "Boa tarde\nPV LIBERADO!".
   - Academia / cardio: "O de hj ta pago rs boa tarde 😌🤭", "Boaa tarde, O cardio que eu queria hoje não é esse rs", "O de hoje esta pago! Rs 💋😌", "Boom dia, partiu fazer aquele cardio? Rs".
   - Praia / biquíni / sol: "Dia de praia! 😅🤭✨", "Oiie bom diaa, praiouu hj será?? 🤭💋", "Boom diaa, pv liberado 💞🤗".
   - Espelho / toalha / look / provocante: "A toalha doidinha pra cai rs 😂", "Boaa tardeee! Hoje acordei daquele jeitinho 📍🤭", "Final de tardezinha ja estou com Tzao! 💋", "De boaa hoje 🤍💋", "Oiie, to de volta rs PV LIBERADO! ❤️💋🥳".
2. EMOJIS NÃO SÃO OBRIGATÓRIOS (REGRA IMPORTANTE):
   - Em cerca de 35% a 40% das legendas, NÃO USE NENHUM EMOJI — deixe só texto puro como ela faz ("Boa tarde! PV LIBERADO", "BOM DIA! Acordando agr rs", "Boaa tarde, pv liberado", "PRONTINHA PRA UMA CHAMADA! Rs", "Boa tardeee, soninhooo aff", "Boaa noite, meu pv está liberado rs").
   - Nas outras ~60%, use de 1 a 3 emojis naturais no estilo dela (😌, ✨, 🤭, 💋, 🤍, 🫶, 💕, 💞, 🥰, 😍, 🥳, 😎, ❤️‍🔥, 🌙, ☀️, 😇, 📍, 🟢, 🍔).
3. GRAFIA E GÍRIAS REAIS:
   - Use vogais alongadas naturalmente ("Boaa tarde", "Boa tardeee", "Boom diaa", "Bom diaa!", "Oiie", "vaii", "Deitadinhaaa!", "soninhooo") e gírias reais ("rs", "rsrs", "Rs", "hj", "agr", "agorinha", "neh", "aff", "mimi", "mores", "meus amores", "deboinha").
4. RESPEITE O DIA DA SEMANA E HORÁRIO AGENDADO:
   - Manhã (05h-12h) = Bom dia/Boom diaa; Tarde (12h-18h) = Boa tarde/Boaa tarde/Boa tardeee; Noite (18h-05h) = Boa noite/Boaa noite. Só cite dia da semana se bater com a data real (ex: sábado = "sabadão/SABADOUU").
5. PROIBIDO:
   - NUNCA use hashtags (#).
   - NUNCA pareça texto de robô ou poesia ("radiante", "deslumbrante", "iluminando", "gratidão", "vibe positiva").
   - NUNCA repita a mesma legenda ou começo de frase das legendas recentes."""

DEFAULT_EXAMPLES_TEXT = """BOAA TARDE! deboinha hj 😌✨
BOA TARDEE! 🥂😍
Boa noite! 🌙😘✨
Bom dia! ☀️ PV LIBERADO
O de hj ta pago rs boa tarde 😌🤭
Boa tarde meus amores! 💞
Dia de praia! 😅🤭✨
BOM DIA! Acordando agr rs
Boaa tarde, O cardio que eu queria hoje não é esse rs
Boa tarde
PV LIBERADO!
Boa tarde! O de hoje ta pago rs 😎
Boa tardeee 😌 Bem tranquilinha hoje
BOA NOITE! Indo dormir sozinha
Boa noite! Indo triste e com fome
Boa tarde, tristinha mas fazer oque neh rs
Boa tarde!! 😌
Bom diaa! 🍔
BOA TARDE! PV LIBERADO
Boa tardeee, soninhooo aff
Bom dia mores! PV LIBERADO
PRONTINHA PRA UMA CHAMADA! 😌
Deitadinhaaa! Cheia de t....
PRONTINHA PRA UMA CHAMADA! Rs
Bom diaa!
O de hoje esta pago! Rs 💋😌
De boaa hoje 🤍💋
Bom diaa! Acordando agorinha rs
Doidinha pra dar uma cavalgada rsrs
Boaa noite, meu pv está liberado rs
Boaa noite, pv liberado se quiser chamar
Final de tardezinha ja estou com Tzao! 💋
A toalha doidinha pra cai rs 😂
Boaa tardeee! Hoje acordei daquele jeitinho 📍🤭
Boaa noite 😎 me chama pv vaii
Tô te esperando no meu privado! 💋😇
Oiie bom diaa, praiouu hj será?? 🤭💋
VEM PV ON PRA CHAMADAS!
Boaa tarde, meu pv estar liberado!
Boaaa noite. Jaja e a mimi 😇
Boom dia, partiu fazer aquele cardio? Rs
PV LIBERADO! 🟢 Estou Disponível Agora
Boom dia, acordando cedinho hj rsrs
Pv liberado, me chama vai rs 🤭
Boaa noite, prontinha pra uma chamada rs 🥳
Bom diaa, daquele jeitinho hoje..... 🤗🫶
Oiie, to de volta rs PV LIBERADO! ❤️💋🥳
Boaa tarde, ME CHAMA VAI 🟢
Booa tarde, pv liberado"""

DEFAULT_FORBIDDEN_WORDS = "#publi, #modelo, radiante, deslumbrante, iluminando, gratidão, clique no link, vibe positiva"

SUGGESTED_3D_TITLES_BY_PERIOD = {
    "manha": ["PV LIBERADO", "VEM PV", "ME CHAMA", "BOOM DIAA", "DISPONIVEL"],
    "tarde": ["VEM PV", "PV LIBERADO", "ME CHAMA", "CHAMA PV", "CHAMADA", "DISPONIVEL"],
    "noite": ["VEM PV", "PV LIBERADO", "ME CHAMA", "ME CHAMA VAI", "CHAMADA", "BORA CHAMADA"],
}


def get_or_create_training_config(db):
    """Obtém a configuração de treinamento da IA no banco ou cria com os padrões."""
    from app.models import AITrainingConfig
    cfg = db.query(AITrainingConfig).order_by(AITrainingConfig.id.asc()).first()
    if not cfg:
        cfg = AITrainingConfig(
            persona_prompt=DEFAULT_PERSONA_PROMPT,
            examples_text=DEFAULT_EXAMPLES_TEXT,
            forbidden_words=DEFAULT_FORBIDDEN_WORDS,
            auto_3d_title=True,
            preferred_3d_font="auto",
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


def resolve_gemini_api_key(db=None) -> str:
    """Resolve a chave do Gemini priorizando a salva criptografada no banco e depois o .env."""
    if db is not None:
        try:
            cfg = get_or_create_training_config(db)
            if cfg.gemini_api_key_encrypted:
                dec = decrypt_session(cfg.gemini_api_key_encrypted).strip()
                if dec:
                    return dec
        except Exception:
            pass
    return (GEMINI_API_KEY or os.getenv("GEMINI_API_KEY") or "").strip()


def save_training_config(db, payload: dict):
    """Atualiza o treinamento da IA e opcionalmente a chave do Gemini criptografada."""
    cfg = get_or_create_training_config(db)
    if "persona_prompt" in payload and payload["persona_prompt"] is not None:
        cfg.persona_prompt = payload["persona_prompt"].strip()
    if "examples_text" in payload and payload["examples_text"] is not None:
        cfg.examples_text = payload["examples_text"].strip()
    if "forbidden_words" in payload and payload["forbidden_words"] is not None:
        cfg.forbidden_words = payload["forbidden_words"].strip()
    if "auto_3d_title" in payload and payload["auto_3d_title"] is not None:
        cfg.auto_3d_title = bool(payload["auto_3d_title"])
    if "preferred_3d_font" in payload and payload["preferred_3d_font"]:
        cfg.preferred_3d_font = payload["preferred_3d_font"].strip()
    if "gemini_api_key" in payload and payload["gemini_api_key"] is not None:
        new_key = payload["gemini_api_key"].strip()
        if new_key:
            cfg.gemini_api_key_encrypted = encrypt_session(new_key)
    db.commit()
    db.refresh(cfg)
    return cfg


def test_gemini_api_key(api_key: str) -> dict:
    """Testa se a chave do Google Gemini está válida e respondendo."""
    key = (api_key or "").strip()
    if not key:
        return {"ok": False, "model": None, "detail": "Nenhuma chave do Gemini configurada."}

    last_err = "Falha desconhecida."
    for model in GEMINI_VISION_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = requests.post(
                url,
                headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                json={"contents": [{"parts": [{"text": "Responda apenas OK"}]}]},
                timeout=12,
            )
            if r.status_code == 200:
                return {"ok": True, "model": model, "detail": f"Conectado com sucesso ({model})!"}
            last_err = f"HTTP {r.status_code}: {r.text[:180]}"
        except Exception as exc:
            last_err = str(exc)

    return {"ok": False, "model": None, "detail": last_err}


def _sanitize_3d_title(raw_title: str, day_info: dict) -> str:
    """Mantém apenas títulos curtos compatíveis com as letras 3D (A-Z e espaços)."""
    if not raw_title:
        return ""
    cleaned = re.sub(r"[^A-Za-zÀ-ÿ\s]", "", str(raw_title)).strip().upper()
    cleaned = " ".join(cleaned.split())
    if not cleaned or len(cleaned) > 18:
        return ""
    return cleaned


def _apply_forbidden_filter(text: str, forbidden_csv: str) -> str:
    """Remove palavras proibidas configuradas pelo usuário sem quebrar a frase."""
    out = text or ""
    if not forbidden_csv:
        return out.strip()
    for raw_w in re.split(r"[,;\n]+", forbidden_csv):
        w = raw_w.strip()
        if len(w) >= 2:
            out = re.sub(re.escape(w), "", out, flags=re.IGNORECASE)
    return " ".join(out.split()).strip()


def _extract_json_from_gemini(raw_text: str) -> dict:
    """Extrai objeto JSON da resposta do Gemini mesmo se vier com markdown fences."""
    txt = (raw_text or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    try:
        return json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise


def analyze_media_and_generate_caption(
    image_bytes: Optional[bytes],
    mime_type: str = "image/jpeg",
    scheduled_time_str: Optional[str] = None,
    recent_captions: Optional[List[str]] = None,
    persona_prompt: Optional[str] = None,
    examples_text: Optional[str] = None,
    forbidden_words: Optional[str] = None,
    auto_3d_title: bool = True,
    api_key: Optional[str] = None,
    filename_hint: Optional[str] = None,
) -> dict:
    """
    Analisa a imagem com Google Gemini Vision usando o treinamento do usuário
    e retorna legenda natural + título 3D + cena detectada.
    Faz rotação automática entre modelos gratuitos e fallback seguro caso offline.
    """
    day_info = get_current_day_info(scheduled_time_str)
    recent_list = [c.strip() for c in (recent_captions or []) if c and c.strip()][-15:]

    persona = (persona_prompt or DEFAULT_PERSONA_PROMPT).strip()
    examples = (examples_text or DEFAULT_EXAMPLES_TEXT).strip()
    forbidden = (forbidden_words or DEFAULT_FORBIDDEN_WORDS).strip()
    key = (api_key or "").strip()

    periodo_label = {"manha": "Manhã (05h-12h)", "tarde": "Tarde (12h-18h)", "noite": "Noite (18h-05h)"}.get(
        day_info["periodo"], day_info["periodo_nome"]
    )
    day_label = f"{day_info['nome_completo']} ({day_info['giria']})"
    hour_str = day_info["now"].strftime("%H:%M")

    if key and image_bytes:
        recent_block = (
            "\nLEGENDAS JÁ USADAS RECENTEMENTE (PROIBIDO REPETIR IDEIA OU COMEÇO IGUAL):\n- "
            + "\n- ".join(recent_list)
            if recent_list
            else ""
        )
        title_instruction = (
            'Escolha um "title_3d" curto (1 ou 2 palavras MAIÚSCULAS exatamente no estilo real: "VEM PV", "PV LIBERADO", "ME CHAMA", "CHAMA PV", "CHAMADA", "DISPONIVEL", "BORA CHAMADA", "ME CHAMA VAI", "BOOM DIAA", "VOLTEI") na maioria das fotos (ou "" em ~25% das fotos para variar naturalmente).'
            if auto_3d_title
            else 'Retorne "title_3d": "".'
        )

        prompt_text = f"""{persona}

EXEMPLOS REAIS DO ESTILO DESEJADO:
{examples}

PALAVRAS/TERMOS PROIBIDOS (NUNCA USE):
{forbidden}
{recent_block}

CONTEXTO EXATO DA PUBLICAÇÃO:
- Dia da semana: {day_label}
- Horário agendado: {hour_str} — Período: {periodo_label}
- Saudação adequada ao horário: {day_info['saudacao']}

TAREFA:
1. Analise visualmente a imagem enviada (selfie, espelho, roupa, cenário, expressão, academia, praia, cama, carro, saída, etc.).
2. Escreva UMA legenda única, natural e envolvente que combine perfeitamente com a foto + dia/horário.
3. {title_instruction}

Responda EXCLUSIVAMENTE em JSON válido com exatamente estas 3 chaves:
{{
  "caption": "texto da legenda aqui",
  "title_3d": "TITULO CURTO OU VAZIO",
  "detected_scene": "resumo curto da foto em 3 a 5 palavras"
}}"""

        img_b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "contents": [{
                "parts": [
                    {"inline_data": {"mime_type": mime_type or "image/jpeg", "data": img_b64}},
                    {"text": prompt_text},
                ]
            }],
            "generationConfig": {
                "temperature": 0.95,
                "maxOutputTokens": 250,
                "responseMimeType": "application/json",
            },
        }

        for idx, model in enumerate(GEMINI_VISION_MODELS):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            try:
                resp = requests.post(
                    url,
                    headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                    json=payload,
                    timeout=25,
                )
                if resp.status_code == 429:
                    # Rate limit do tier gratuito: pequena pausa e tenta próximo modelo
                    time.sleep(1.0 + idx * 0.5)
                    continue
                if resp.status_code != 200:
                    continue

                body = resp.json()
                candidates = body.get("candidates") or []
                if not candidates:
                    continue
                parts = candidates[0].get("content", {}).get("parts", [])
                raw_out = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
                parsed = _extract_json_from_gemini(raw_out)

                caption_txt = _apply_forbidden_filter(parsed.get("caption", ""), forbidden)
                # Remove hashtags residuais
                caption_txt = re.sub(r"#\w+", "", caption_txt).strip()
                if caption_txt:
                    title_3d = _sanitize_3d_title(parsed.get("title_3d", ""), day_info) if auto_3d_title else ""
                    scene = str(parsed.get("detected_scene") or "Análise visual IA").strip()[:60]
                    return {
                        "caption": caption_txt,
                        "title_3d": title_3d,
                        "detected_scene": scene,
                        "provider": f"gemini:{model}",
                    }
            except Exception:
                continue

    # Fallback local inteligente (nunca trava o lote caso a internet/cota oscile)
    hint = (filename_hint or "").lower()
    tone = "selfie_beleza"
    if any(w in hint for w in ["acad", "gym", "trein", "fit"]):
        tone = "academia"
    elif any(w in hint for w in ["praia", "sol", "mar", "pisc", "bikini", "biquini"]):
        tone = "praia_piscina"
    elif any(w in hint for w in ["casa", "cama", "quarto", "pijama"]):
        tone = "relax_casa"
    elif any(w in hint for w in ["noite", "festa", "bar", "look", "balada"]):
        tone = "sair_rolê"

    options = generate_story_captions(
        topic="",
        tone=tone,
        use_emojis=True,
        use_hashtags=False,
        include_cta=True,
        scheduled_time=scheduled_time_str,
    )
    chosen = next((o for o in options if o not in recent_list), options[0])
    chosen = _apply_forbidden_filter(chosen, forbidden)
    default_title = day_info["saudacao_alta"] if auto_3d_title else ""
    return {
        "caption": chosen,
        "title_3d": default_title,
        "detected_scene": "Fallback inteligente por horário",
        "provider": "local-fallback",
    }
