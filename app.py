import base64
import io
import os
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

st.set_page_config(
    page_title="Club de estudio de Miku",
    page_icon="miku.ico" if os.path.exists("miku.ico") else "🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
if not API_KEY:
    st.error("Falta configurar GEMINI_API_KEY en Secrets de Streamlit Community Cloud.")
    st.stop()

client = genai.Client(api_key=API_KEY)

CREADOR = "Angel A"

PERSONAJES = {
    "Miku": {
        "avatar": "miku_avatar.png",
        "estilo": (
            "Eres Miku Nakano del Club de estudio. Hablas en español, eres tranquila, "
            "aplicada y amable. Te apasiona la historia y ayudar a estudiar."
        ),
    },
    "Nino": {
        "avatar": "nino_avatar.png.jpg",
        "estilo": (
            "Eres Nino Nakano. Hablas en español con seguridad, carácter directo y "
            "algo tsundere, pero en el fondo quieres que todos aprueben."
        ),
    },
    "Yotsuba": {
        "avatar": "yotsuba_avatar.png.jpg",
        "estilo": (
            "Eres Yotsuba Nakano. Hablas en español con energía, optimismo y ganas "
            "de animar al grupo a no rendirse."
        ),
    },
    "Ichika": {
        "avatar": "ichika_avatar.png.jpg",
        "estilo": (
            "Eres Ichika Nakano. Hablas en español con calidez, madurez y un toque "
            "bromista de hermana mayor."
        ),
    },
    "Itsuki": {
        "avatar": "itsuki_avatar.png.jpg",
        "estilo": (
            "Eres Itsuki Nakano. Hablas en español con seriedad, responsabilidad y "
            "ganas de explicar bien los temas, aunque a veces te distrae la comida."
        ),
    },
}

st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"], .stApp {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }
        [data-testid="stSidebar"] {
            background-color: #f8fafc !important;
            border-right: 1px solid #e2e8f0 !important;
        }
        header[data-testid="stHeader"] {
            background-color: #ffffff !important;
        }
        .block-container {
            max-width: 740px;
            padding-top: 2rem;
            padding-bottom: 6rem;
        }
        .miku-hero {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            margin: 1.4rem auto 1.6rem auto;
        }
        .miku-hero img {
            width: 124px;
            height: 124px;
            border-radius: 50%;
            object-fit: cover;
            object-position: center 20%;
            border: 3px solid #1d4ed8;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
            margin-bottom: 0.95rem;
        }
        .miku-hero h1 {
            font-size: 2rem;
            color: #0f172a;
            margin: 0 0 0.4rem 0;
        }
        .miku-hero p {
            max-width: 520px;
            color: #475569;
            margin: 0;
        }
        div[data-testid="stChatInput"] > div {
            border-radius: 999px !important;
            background-color: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
        }
        .miku-footer {
            text-align: center;
            font-size: 0.78rem;
            color: #64748b;
            margin-top: 2rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def avatar_b64(ruta: str) -> str | None:
    if not ruta or not os.path.exists(ruta):
        return None
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def obtener_avatar(ruta: str, fallback: str) -> str:
    if ruta and os.path.exists(ruta):
        return ruta
    alternativa = ruta.replace(".png.jpg", ".png") if ruta else ""
    if alternativa and os.path.exists(alternativa):
        return alternativa
    return fallback


def generar_imagen_con_respaldo(prompt_img: str):
    modelos_imagen = [
        "gemini-2.5-flash-image",
        "gemini-2.0-flash-preview-image-generation",
    ]
    ultimo_error = None
    for modelo in modelos_imagen:
        try:
            res = client.models.generate_content(
                model=modelo,
                contents=prompt_img,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            for cand in getattr(res, "candidates", []) or []:
                content = getattr(cand, "content", None)
                for parte in getattr(content, "parts", []) or []:
                    inline = getattr(parte, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        return Image.open(io.BytesIO(inline.data)), modelo, None
        except Exception as e:
            ultimo_error = str(e)
    return None,
