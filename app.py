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
        .block-container {
            max-width: 740px;
            padding-top: 2rem;
            padding-bottom: 6rem;
        }
