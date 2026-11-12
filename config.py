import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")

# Если ключа нет в .env, ищем его в Streamlit Secrets
if not API_KEY:
    try:
        import streamlit as st
        API_KEY = st.secrets.get("OPENROUTER_API_KEY")
    except Exception:
        API_KEY = None

if not API_KEY:
    raise ValueError(
        "API-ключ OpenRouter не найден. "
        "Проверь .env или Streamlit Secrets."
    )

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)

MODEL = "openrouter/free"
VISION_MODEL = "nvidia/nemotron-3.5-super-vl:free"
