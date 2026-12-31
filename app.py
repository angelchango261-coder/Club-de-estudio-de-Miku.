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
        return base64.b64encode(f.read()).decode("utf-8")


def es_solicitud_imagen(texto):
    t = texto.lower().strip()
    claves = [
        "genera una imagen",
        "generar una imagen",
        "crea una imagen",
        "dibuja",
        "dibujame",
        "dibújame",
        "haz una imagen",
        "imagen de",
        "ilustra",
    ]
    return any(c in t for c in claves)


def stream_texto(texto):
    for palabra in texto.split(" "):
        yield palabra + " "
        time.sleep(0.015)


def generar_imagen_directa(prompt_img):
    modelos = ["gemini-2.5-flash-image", "gemini-2.0-flash-preview-image-generation"]
    ultimo_error = None
    for modelo in modelos:
        try:
            res = client.models.generate_content(
                model=modelo,
                contents=prompt_img,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            for cand in getattr(res, "candidates", None) or []:
                content = getattr(cand, "content", None)
                for parte in getattr(content, "parts", None) or []:
                    inline = getattr(parte, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        return Image.open(io.BytesIO(inline.data)), None
        except Exception as e:
            ultimo_error = str(e)
    return None, ultimo_error


def responder_chat(historial, personaje_actual):
    historial_texto = "\n".join(
        f"{m['role']}: {m.get('content', '')}" for m in historial[-8:] if m.get("content")
    )
    prompt = (
        f"{personaje_actual['estilo']} Hablas en español. "
        f"Tu creador es {CREADOR}; si te preguntan quién te creó o hizo este club, responde {CREADOR}. "
        "Si el usuario responde un cuestionario, evalúa cada respuesta y explica brevemente.\n"
        f"Conversación:\n{historial_texto}"
    )
    res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    return res.text or "No pude generar una respuesta."


if "personaje" not in st.session_state:
    st.session_state.personaje = "Miku"
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "prompt_pendiente" not in st.session_state:
    st.session_state.prompt_pendiente = None
if "regenerar_idx" not in st.session_state:
    st.session_state.regenerar_idx = None

with st.sidebar:
    st.subheader("Club de estudio")
    opciones = list(PERSONAJES.keys())
    idx = opciones.index(st.session_state.personaje) if st.session_state.personaje in opciones else 0
    st.session_state.personaje = st.selectbox("Compañera", opciones, index=idx)
    if st.button("Limpiar chat", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

personaje_actual = PERSONAJES[st.session_state.personaje]
avatar_asistente = obtener_avatar(personaje_actual["avatar"], "🎧")
avatar_usuario = obtener_avatar("angel_avatar.png", "🧑")

if not st.session_state.mensajes:
    b64 = avatar_b64(personaje_actual["avatar"])
    img_html = '<img src="data:image/png;base64,' + b64 + '" alt="avatar">' if b64 else ""
    st.markdown(
        '<div class="miku-hero">'
        + img_html
        + "<h1>¿Qué quieres aprender?</h1>"
        + "<p>Club de estudio con "
        + st.session_state.personaje
        + ": pide temas, cuestionarios o imágenes directo aquí.</p>"
        + "</div>",
        unsafe_allow_html=True,
    )
    if st.button("¿Por qué la derivada de x² es 2x?", use_container_width=True):
        st.session_state.prompt_pendiente = "¿Por qué la derivada de x² es 2x?"
        st.rerun()

for i, msg in enumerate(st.session_state.mensajes):
    icono = avatar_asistente if msg["role"] == "assistant" else avatar_usuario
    with st.chat_message(msg["role"], avatar=icono):
        if msg.get("content"):
            st.markdown(msg["content"])
        if msg.get("image_bytes"):
            st.image(Image.open(io.BytesIO(msg["image_bytes"])), caption=msg.get("caption", ""))

    if msg["role"] == "assistant" and i == len(st.session_state.mensajes) - 1:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            if st.button("Cuestionario", key=f"q_{i}", use_container_width=True):
                st.session_state.prompt_pendiente = "Hazme un cuestionario breve de 3 preguntas sobre lo último."
                st.rerun()
        with c2:
            if st.button("Resumir", key=f"s_{i}", use_container_width=True):
                st.session_state.prompt_pendiente = "Resume la respuesta anterior en 3 puntos cortos."
                st.rerun()
        with c3:
            if st.button("Reintentar", key=f"r_{i}", use_container_width=True):
                st.session_state.regenerar_idx = i
                st.rerun()
        with c4:
            with st.popover("Copiar", use_container_width=True):
                st.code(msg.get("content", ""), language=None)

pregunta = st.chat_input("Pregunta lo que quieras o pide una imagen")
if st.session_state.prompt_pendiente and not pregunta:
    pregunta = st.session_state.prompt_pendiente
    st.session_state.prompt_pendiente = None

if st.session_state.regenerar_idx is not None and not pregunta:
    idx_reg = st.session_state.regenerar_idx
    st.session_state.regenerar_idx = None
    if 0 <= idx_reg < len(st.session_state.mensajes):
        prev = st.session_state.mensajes[:idx_reg]
        with st.chat_message("assistant", avatar=avatar_asistente):
            try:
                nueva = responder_chat(prev, personaje_actual)
            except Exception as e:
                nueva = f"Error al regenerar: {e}"
            st.write_stream(stream_texto(nueva))
        st.session_state.mensajes[idx_reg] = {"role": "assistant", "content": nueva}
        st.rerun()

if pregunta:
    st.session_state.mensajes.append({"role": "user", "content": pregunta})
    with st.chat_message("user", avatar=avatar_usuario):
        st.markdown(pregunta)

    with st.chat_message("assistant", avatar=avatar_asistente):
        if es_solicitud_imagen(pregunta):
            with st.spinner("Generando imagen..."):
                img, err = generar_imagen_directa(pregunta)
            if img is not None:
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                texto_img = f"Aquí tienes la imagen para: {pregunta}"
                st.write_stream(stream_texto(texto_img))
                st.image(img, caption=pregunta)
                st.session_state.mensajes.append(
                    {
                        "role": "assistant",
                        "content": texto_img,
                        "image_bytes": buf.getvalue(),
                        "caption": pregunta,
                    }
                )
            else:
                aviso = (
                    "Límite de cuota de imágenes alcanzado en el nivel gratuito; el chat sigue activo."
                    if err and ("429" in err or "RESOURCE_EXHAUSTED" in err or "NOT_FOUND" in err)
                    else f"No pude generar la imagen: {err}"
                )
                st.warning(aviso)
                st.session_state.mensajes.append({"role": "assistant", "content": aviso})
        else:
            try:
                respuesta = responder_chat(st.session_state.mensajes, personaje_actual)
            except Exception as e:
                respuesta = f"Error al consultar el chat: {e}"
            st.write_stream(stream_texto(respuesta))
            st.session_state.mensajes.append({"role": "assistant", "content": respuesta})
    st.rerun()

st.markdown(
    '<div class="miku-footer">Las respuestas pueden tener errores. Comprueba lo importante.</div>',
    unsafe_allow_html=True,
)
