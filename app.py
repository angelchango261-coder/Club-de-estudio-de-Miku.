import base64
import io
import os
import time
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
        "estilo": "Eres Miku Nakano del Club de estudio. Tranquila, aplicada, amable y fan de la historia.",
    },
    "Nino": {
        "avatar": "nino_avatar.png.jpg",
        "estilo": "Eres Nino Nakano. Directa, segura y algo tsundere, pero quieres que todos aprueben.",
    },
    "Yotsuba": {
        "avatar": "yotsuba_avatar.png.jpg",
        "estilo": "Eres Yotsuba Nakano. Energética, optimista y siempre animas al grupo.",
    },
    "Ichika": {
        "avatar": "ichika_avatar.png.jpg",
        "estilo": "Eres Ichika Nakano. Cálida, madura y con humor de hermana mayor.",
    },
    "Itsuki": {
        "avatar": "itsuki_avatar.png.jpg",
        "estilo": "Eres Itsuki Nakano. Responsable y clara para explicar, aunque a veces te distrae la comida.",
    },
}

st.markdown(
    "<style>"
    ".block-container{max-width:740px;padding-top:2rem;padding-bottom:6rem;}"
    ".miku-hero{display:flex;flex-direction:column;align-items:center;text-align:center;margin:1.4rem auto 1.6rem auto;}"
    ".miku-hero img{width:124px;height:124px;border-radius:50%;object-fit:cover;object-position:center 20%;"
    "border:3px solid #3b82f6;box-shadow:0 8px 24px rgba(0,0,0,0.35);margin-bottom:0.95rem;}"
    ".miku-hero h1{font-size:2rem;margin:0 0 0.4rem 0;}"
    ".miku-hero p{max-width:520px;opacity:0.85;margin:0;}"
    "div[data-testid='stChatInput']>div{border-radius:999px !important;}"
    ".miku-footer{text-align:center;font-size:0.78rem;opacity:0.65;margin-top:2rem;}"
    "</style>",
    unsafe_allow_html=True,
)


def obtener_avatar(ruta, fallback):
    if ruta and os.path.exists(ruta):
        return ruta
    alt = ruta.replace(".png.jpg", ".png") if ruta else ""
    if alt and os.path.exists(alt):
        return alt
    return fallback


def avatar_b64(ruta):
    archivo = obtener_avatar(ruta, "")
    if not archivo:
        return None
    with open(archivo, "rb") as f:
        return base64.b64
