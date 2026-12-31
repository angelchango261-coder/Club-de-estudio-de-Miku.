import base64
import io
import json
import os
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

st.set_page_config(
    page_title="Club de estudio de Miku",
    page_icon="miku.ico" if os.path.exists("miku.ico") else "🎧",
    layout="wide",
)

API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
if not API_KEY:
    st.error("Falta configurar GEMINI_API_KEY en Secrets de Streamlit Community Cloud.")
    st.stop()

client = genai.Client(api_key=API_KEY)

CREADOR = "Ángel"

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
}

st.markdown(
    """
    <style>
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
    return ruta if ruta and os.path.exists(ruta) else fallback


if "personaje" not in st.session_state:
    st.session_state.personaje = "Miku"
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "prompt_pendiente" not in st.session_state:
    st.session_state.prompt_pendiente = None

with st.sidebar:
    st.subheader("Club de estudio")
    st.session_state.personaje = st.selectbox(
        "Compañera",
        list(PERSONAJES.keys()),
        index=list(PERSONAJES.keys()).index(st.session_state.personaje),
    )
    modo = st.radio("Herramienta", ["Chat", "Imágenes"], index=0)
    if st.button("Limpiar chat", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

personaje_actual = PERSONAJES[st.session_state.personaje]
avatar_asistente = obtener_avatar(personaje_actual["avatar"], "🎧")
avatar_usuario = obtener_avatar("angel_avatar.png", "🧑")

if modo == "Chat":
    if not st.session_state.mensajes:
        b64 = avatar_b64(personaje_actual["avatar"])
        img_html = (
            f'<img src="data:image/png;base64,{b64}" alt="{st.session_state.personaje}">'
            if b64
            else ""
        )
        st.markdown(
            f"""
            <div class="miku-hero">
                {img_html}
                <h1>¿Qué quieres aprender?</h1>
                <p>Club de estudio con {st.session_state.personaje}: haz una pregunta clara y estudia a tu ritmo.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            if st.button("¿Por qué la derivada de x² es 2x?", use_container_width=True):
                st.session_state.prompt_pendiente = "¿Por qué la derivada de x² es 2x?"
                st.rerun()

    for msg in st.session_state.mensajes:
        icono = avatar_asistente if msg["role"] == "assistant" else avatar_usuario
        with st.chat_message(msg["role"], avatar=icono):
            st.markdown(msg["content"])

    pregunta = st.chat_input("Pregunta lo que quieras")
    if st.session_state.prompt_pendiente and not pregunta:
        pregunta = st.session_state.prompt_pendiente
        st.session_state.prompt_pendiente = None

    if pregunta:
        st.session_state.mensajes.append({"role": "user", "content": pregunta})
        with st.chat_message("user", avatar=avatar_usuario):
            st.markdown(pregunta)

        historial_texto = "\n".join(
            f"{m['role']}: {m['content']}" for m in st.session_state.mensajes[-8:]
        )
        prompt_completo = (
            f"{personaje_actual['estilo']} El usuario se llama {CREADOR}.\n"
            f"Conversación reciente:\n{historial_texto}\n"
            f"Responde de forma clara y útil."
        )

        with st.chat_message("assistant", avatar=avatar_asistente):
            try:
                res = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt_completo,
                )
                respuesta = res.text or "No pude generar una respuesta."
            except Exception as e:
                respuesta = f"Error al consultar el chat: {e}"
            st.markdown(respuesta)
            st.session_state.mensajes.append({"role": "assistant", "content": respuesta})

    st.markdown(
        '<div class="miku-footer">Las respuestas pueden tener errores. Comprueba lo importante.</div>',
        unsafe_allow_html=True,
    )

else:
    st.subheader("Generador de imágenes")
    prompt_img = st.text_input("Describe la imagen que quieres generar")
    if st.button("Generar imagen") and prompt_img:
        try:
            res = client.models.generate_content(
                model="gemini-2.5-flash-image",
                contents=prompt_img,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            mostrada = False
            for parte in res.candidates[0].content.parts:
                if getattr(parte, "inline_data", None):
                    img = Image.open(io.BytesIO(parte.inline_data.data))
                    st.image(img, caption=prompt_img)
                    mostrada = True
            if not mostrada:
                st.info("No se recibió ninguna imagen en la respuesta.")
        except Exception as e:
            texto_err = str(e)
            if "429" in texto_err or "RESOURCE_EXHAUSTED" in texto_err:
                st.warning(
                    "Límite de cuota de imágenes alcanzado en el nivel gratuito; el chat sigue activo."
                )
            else:
                st.error(f"Error al generar la imagen: {texto_err}")
