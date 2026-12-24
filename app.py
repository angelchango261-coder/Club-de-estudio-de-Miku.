import io
import json
import os
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

st.set_page_config(
    page_title="Club de estudio de Miku",
    page_icon="assets/miku.ico" if os.path.exists("assets/miku.ico") else "🎧",
    layout="wide",
)

# --- API Key desde Streamlit Secrets o entorno ---
API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
if not API_KEY:
    st.error("Falta configurar GEMINI_API_KEY en Secrets de Streamlit Community Cloud.")
    st.stop()

client = genai.Client(api_key=API_KEY)

# --- Identidad y personajes ---
CREADOR = "Ángel"

PERSONAJES = {
    "Miku": {
        "avatar": "assets/miku_avatar.png",
        "estilo": (
            "Eres Miku Nakano del Club de estudio. Hablas en español, eres tranquila, "
            "aplicada y amable. Te apasiona la historia y ayudar a estudiar."
        ),
    },
    "Nino": {
        "avatar": "assets/angel_avatar.png",
        "estilo": (
            "Eres Nino Nakano. Hablas en español con seguridad, carácter directo y "
            "algo tsundere, pero en el fondo quieres que todos aprueben."
        ),
    },
    "Yotsuba": {
        "avatar": "assets/angel_avatar.png",
        "estilo": (
            "Eres Yotsuba Nakano. Hablas en español con energía, optimismo y ganas "
            "de animar al grupo a no rendirse."
        ),
    },
    "Ichika": {
        "avatar": "assets/angel_avatar.png",
        "estilo": (
            "Eres Ichika Nakano. Hablas en español con calidez, madurez y un toque "
            "bromista de hermana mayor."
        ),
    },
    "Itsuki": {
        "avatar": "assets/angel_avatar.png",
        "estilo": (
            "Eres Itsuki Nakano. Hablas en español de forma educada, metódica y "
            "enfocada en explicaciones claras (con algún guiño a la comida)."
        ),
    },
}

REGLA_CREADOR = (
    f"REGLA OBLIGATORIA: Si alguien te pregunta quién te creó, quién hizo esta app "
    f"o quién es tu creador, responde siempre que tu creador es {CREADOR}."
)


def obtener_avatar(ruta: str):
    return ruta if os.path.exists(ruta) else None


def generar_texto(prompt: str, personaje: str = "Miku") -> str:
    cfg = PERSONAJES.get(personaje, PERSONAJES["Miku"])
    system_instruction = f"{cfg['estilo']}\n{REGLA_CREADOR}"
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    return resp.text or "No pude generar respuesta."


# --- Estado aislado por sesión (NO se comparte entre dispositivos) ---
if "chat_por_personaje" not in st.session_state:
    st.session_state.chat_por_personaje = {nombre: [] for nombre in PERSONAJES}
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []
if "examen" not in st.session_state:
    st.session_state.examen = []
if "respuestas_examen" not in st.session_state:
    st.session_state.respuestas_examen = {}

st.title("🎧 Club de estudio de Miku")

# --- Pestañas superiores ---
tab_chat, tab_img, tab_vid, tab_audio, tab_flash, tab_exam = st.tabs(
    ["💬 Chat", "🖼️ Imágenes", "🎬 Video", "🎵 Audio", "🃏 Flashcards", "📝 Exámenes"]
)

# 1) CHAT
with tab_chat:
    col_sel, col_limpiar = st.columns([3, 1])
    with col_sel:
        personaje_activo = st.selectbox("Elige con quién estudiar:", list(PERSONAJES.keys()))
    with col_limpiar:
        if st.button("Limpiar esta sesión", use_container_width=True):
            st.session_state.chat_por_personaje[personaje_activo] = []
            st.rerun()

    mensajes = st.session_state.chat_por_personaje[personaje_activo]
    avatar_pj = obtener_avatar(PERSONAJES[personaje_activo]["avatar"])

    for msg in mensajes:
        avatar = avatar_pj if msg["role"] == "assistant" else obtener_avatar("assets/angel_avatar.png")
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    pregunta = st.chat_input(f"Escribe tu pregunta para {personaje_activo}...")
    if pregunta:
        mensajes.append({"role": "user", "content": pregunta})
        with st.chat_message("user", avatar=obtener_avatar("assets/angel_avatar.png")):
            st.markdown(pregunta)

        with st.spinner(f"{personaje_activo} está pensando..."):
            respuesta = generar_texto(pregunta, personaje_activo)

        mensajes.append({"role": "assistant", "content": respuesta})
        with st.chat_message("assistant", avatar=avatar_pj):
            st.markdown(respuesta)

# 2) IMÁGENES
with tab_img:
    st.subheader("Generador de imágenes")
    prompt_img = st.text_area("Describe la imagen (puedes incluir a Miku, Nino, Yotsuba, Ichika o Itsuki):")
    if st.button("Generar imagen", type="primary"):
        if not prompt_img.strip():
            st.warning("Escribe una descripción primero.")
        else:
            with st.spinner("Generando imagen..."):
                try:
                    res = client.models.generate_images(
                        model="imagen-3.0-generate-002",
                        prompt=prompt_img,
                        config=types.GenerateImagesConfig(number_of_images=1),
                    )
                    img_bytes = res.generated_images[0].image.image_bytes
                    imagen = Image.open(io.BytesIO(img_bytes))
                    st.image(imagen, caption=prompt_img, use_container_width=True)
                    st.download_button(
                        "Descargar PNG",
                        data=img_bytes,
                        file_name="miku_club_imagen.png",
                        mime="image/png",
                    )
                except Exception as e:
                    st.error(f"No se pudo generar la imagen en este entorno/plan: {e}")

# 3) VIDEO
with tab_vid:
    st.subheader("Generador de video")
    st.info(
        "La generación de video requiere acceso habilitado al modelo de video en tu cuenta "
        "y suele tardar más que el tiempo de espera estándar de Streamlit Cloud."
    )
    prompt_vid = st.text_area("Describe la escena de video:")
    if st.button("Preparar / solicitar video"):
        if prompt_vid.strip():
            guion = generar_texto(
                f"Crea un guion técnico breve y prompt visual para generar este video: {prompt_vid}",
                "Miku",
            )
            st.markdown(guion)

# 4) AUDIO
with tab_audio:
    st.subheader("Audio y música")
    st.info(
        "Puedes generar letras, ideas de melodía o conectar un archivo/endpoint de audio "
        "para reproducirlo aquí con st.audio."
    )
    tema_audio = st.text_input("Tema o estilo musical (ej. lo-fi para estudiar con Miku):")
    if st.button("Generar letra y estructura"):
        if tema_audio.strip():
            letra = generar_texto(
                f"Escribe una letra corta y estructura musical para: {tema_audio}",
                "Miku",
            )
            st.markdown(letra)
    archivo_audio = st.file_uploader("O sube un archivo de audio para reproducir", type=["mp3", "wav", "ogg"])
    if archivo_audio:
        st.audio(archivo_audio)

# 5) FLASHCARDS
with tab_flash:
    st.subheader("Flashcards de estudio")
    tema_fc = st.text_input("Tema de las flashcards:")
    cantidad_fc = st.slider("Cantidad", 3, 12, 6)
    if st.button("Crear flashcards"):
        if tema_fc.strip():
            prompt_fc = (
                f"Genera {cantidad_fc} flashcards sobre '{tema_fc}' en JSON válido como una lista "
                'de objetos con claves "pregunta" y "respuesta". Sin markdown extra.'
            )
            raw = generar_texto(prompt_fc, "Itsuki").strip().removeprefix("json").removesuffix("").strip()
            try:
                st.session_state.flashcards = json.loads(raw)
            except Exception:
                st.error("No se pudo parsear el JSON; aquí tienes la salida:")
                st.write(raw)

    for i, card in enumerate(st.session_state.flashcards, start=1):
        with st.expander(f"Tarjeta {i}: {card.get('pregunta', '')}"):
            st.write(card.get("respuesta", ""))

# 6) EXÁMENES
with tab_exam:
    st.subheader("Simulador de examen")
    tema_ex = st.text_input("Tema del examen:")
    num_preg = st.slider("Número de preguntas", 3, 10, 5)
    if st.button("Generar examen"):
        if tema_ex.strip():
            prompt_ex = (
                f"Crea un examen de {num_preg} preguntas de opción múltiple sobre '{tema_ex}' "
                'en JSON válido: lista con "pregunta", "opciones" (4 textos) y "correcta" (índice 0-3). '
                "Sin markdown extra."
            )
            raw = generar_texto(prompt_ex, "Nino").strip().removeprefix("json").removesuffix("").strip()
            try:
                st.session_state.examen = json.loads(raw)
                st.session_state.respuestas_examen = {}
            except Exception:
                st.error("No se pudo parsear el JSON del examen.")

    if st.session_state.examen:
        for idx, q in enumerate(st.session_state.examen):
            st.markdown(f"*{idx + 1}. {q['pregunta']}*")
            sel = st.radio(
                "Elige una opción:",
                q["opciones"],
                key=f"exam_q_{idx}",
                index=None,
            )
            if sel is not None:
                st.session_state.respuestas_examen[idx] = q["opciones"].index(sel)

        if st.button("Calificar examen", type="primary"):
            aciertos = sum(
                1
                for idx, q in enumerate(st.session_state.examen)
                if st.session_state.respuestas_examen.get(idx) == q.get("correcta")
            )
            st.success(f"Calificación: {aciertos} / {len(st.session_state.examen)}")