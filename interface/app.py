
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from pipeline.agent import run_agent
from pipeline.vision import recognize_image
from database.history import (
    init_database,
    get_history,
    delete_solution,
    clear_history
)


# ==================================================
# DATABASE
# ==================================================

init_database()


# ==================================================
# MATH MARKDOWN RENDERER
# ==================================================

def render_math_markdown(text):
    """
    Отображает Markdown и LaTeX в Streamlit.
    Поддерживает:
    \\[ ... \\]
    \\( ... \\)
    $$ ... $$
    $ ... $
    """

    if not text:
        st.info("Текст отсутствует.")
        return

    text = str(text)

    text = text.replace(r"\[", "$$")
    text = text.replace(r"\]", "$$")
    text = text.replace(r"\(", "$")
    text = text.replace(r"\)", "$")

    st.markdown(text)


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="Лемма — MathAgent",
    page_icon="∑",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# DESIGN SYSTEM
# ==================================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(ellipse at 80% 5%, #142D59 0%, transparent 38%),
        radial-gradient(ellipse at 5% 85%, #102B50 0%, transparent 35%),
        #080D19;
    color: #F1F5FF;
}

[data-testid="stHeader"] {
    background: rgba(8, 13, 25, 0.75);
}

[data-testid="stToolbar"] {
    background: transparent;
}

.stApp::before {
    content: "";
    position: fixed;
    width: 420px;
    height: 420px;
    top: 10%;
    right: -150px;
    border-radius: 50%;
    background: rgba(37, 99, 235, 0.12);
    filter: blur(100px);
    animation: ambient 9s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 0;
}

.stApp::after {
    content: "";
    position: fixed;
    width: 350px;
    height: 350px;
    bottom: -120px;
    left: 20%;
    border-radius: 50%;
    background: rgba(56, 130, 246, 0.10);
    filter: blur(100px);
    animation: ambient 12s ease-in-out infinite alternate-reverse;
    pointer-events: none;
    z-index: 0;
}

@keyframes ambient {
    from { transform: translate(0, 0) scale(0.9); }
    to { transform: translate(-50px, 35px) scale(1.2); }
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 4rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101B31 0%, #0B1325 100%);
    border-right: 1px solid rgba(91, 145, 255, 0.18);
}

[data-testid="stSidebar"] * {
    color: #DCE8FF;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1 {
    color: #FFFFFF;
    letter-spacing: 1px;
}

[data-testid="stSidebar"] label {
    color: #B8C9E8 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 10px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(35, 66, 115, 0.18);
    border: 1px solid rgba(91, 145, 255, 0.08);
    border-radius: 10px;
    padding: 10px;
    transition: all 0.25s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(37, 99, 235, 0.25);
    border-color: rgba(91, 145, 255, 0.45);
    transform: translateX(4px);
}

.hero-title {
    font-size: clamp(34px, 5vw, 58px);
    line-height: 1.15;
    font-weight: 800;
    letter-spacing: -2px;
    color: #FFFFFF;
    margin-bottom: 12px;
}

.gradient-text {
    background: linear-gradient(100deg, #FFFFFF 0%, #8AB8FF 45%, #3985FF 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.hero-subtitle {
    color: #9BAFD0;
    font-size: 16px;
    line-height: 1.7;
    margin-bottom: 28px;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    padding: 8px 14px;
    border: 1px solid rgba(75, 222, 159, 0.25);
    border-radius: 30px;
    background: rgba(20, 130, 90, 0.10);
    color: #77E8B4;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 22px;
}

.status-dot {
    width: 8px;
    height: 8px;
    background: #4ADE9F;
    border-radius: 50%;
    box-shadow: 0 0 12px #4ADE9F;
    animation: pulse 1.8s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.45; }
}

.input-panel {
    background: linear-gradient(145deg, rgba(24, 42, 72, 0.88), rgba(13, 24, 43, 0.95));
    border: 1px solid rgba(100, 156, 255, 0.24);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 15px 55px rgba(0, 0, 0, 0.22);
    margin-bottom: 20px;
    transition: border 0.3s ease;
}

.input-panel:hover {
    border-color: rgba(100, 156, 255, 0.48);
}

.stTextArea textarea {
    background: #0D172A !important;
    color: #F1F6FF !important;
    border: 1px solid #29436C !important;
    border-radius: 12px !important;
    font-size: 16px !important;
}

.stTextArea textarea:focus {
    border-color: #5796FF !important;
    box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.18) !important;
}

.stTextArea textarea::placeholder {
    color: #7186A8 !important;
}

[data-testid="stFileUploader"] {
    background: rgba(12, 25, 46, 0.85);
    border: 1px dashed #456A9D;
    border-radius: 12px;
    padding: 12px;
    position: relative;
    z-index: 10;
}
div.stButton > button {
    background: linear-gradient(110deg, #2563EB, #438CFF, #2563EB);
    background-size: 200% 100%;
    color: #FFFFFF !important;
    border: 1px solid rgba(140, 185, 255, 0.35);
    border-radius: 12px;
    min-height: 48px;
    font-size: 15px;
    font-weight: 700;
    transition: all 0.3s ease;
}

div.stButton > button:hover {
    background-position: 100% 0;
    transform: translateY(-2px);
    box-shadow: 0 12px 35px rgba(37, 99, 235, 0.35);
}

.feature-card {
    background: linear-gradient(145deg, rgba(24, 44, 77, 0.85), rgba(12, 23, 42, 0.92));
    border: 1px solid rgba(91, 145, 255, 0.18);
    border-radius: 15px;
    padding: 18px;
    min-height: 120px;
    transition: all 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: rgba(91, 145, 255, 0.55);
}

.feature-number {
    color: #5B9AFF;
    font-size: 25px;
    font-weight: 800;
}

.feature-name {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 700;
    margin-top: 5px;
}

.feature-description {
    color: #8EA5C9;
    font-size: 12px;
    margin-top: 5px;
}

h1, h2, h3 {
    color: #F5F8FF;
}

p, label {
    color: #C0CDE3;
}

hr {
    border-color: rgba(91, 145, 255, 0.17);
}

[data-testid="stAlert"] {
    background: #12213B;
    border: 1px solid #31568B;
    border-radius: 12px;
    color: #EAF2FF;
}

@keyframes appear {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

.main .block-container {
    animation: appear 0.7s ease-out;
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 10px 0 15px 0;">
        <div style="
            font-size: 30px;
            font-weight: 800;
            letter-spacing: 1px;
            color: #FFFFFF;
        ">
            ∑ LEMMA
        </div>
        <div style="
            color: #829CC3;
            font-size: 12px;
            letter-spacing: 1px;
            margin-top: 5px;
        ">
            INTELLIGENT MATH SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("##### НАВИГАЦИЯ")

    page = st.radio(
        "Раздел",
        ["Решить задачу", "История решений", "О приложении"],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("""
    <div style="
        background: rgba(37, 99, 235, 0.10);
        border: 1px solid rgba(91, 145, 255, 0.20);
        border-radius: 12px;
        padding: 14px;
    ">
        <div style="
            color: #72A9FF;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
        ">
            SYSTEM STATUS
        </div>
        <div style="
            color: #E1ECFF;
            font-size: 13px;
            margin-top: 8px;
        ">
            ● MathAgent готов
        </div>
        <div style="
            color: #829CC3;
            font-size: 11px;
            margin-top: 5px;
        ">
            Version 0.1
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.caption("© LEMMA MATH AGENT")


# ==================================================
# MAIN PAGE
# ==================================================

if page == "Решить задачу":

    st.markdown("""
    <div class="status-pill">
        <span class="status-dot"></span>
        AI MATHEMATICAL ASSISTANT
    </div>

    <div class="hero-title">
        Математика.<br>
        <span class="gradient-text">Без границ.</span>
    </div>

    <div class="hero-subtitle">
        Решайте сложные задачи, изучайте доказательства
        и проверяйте каждый математический шаг.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="input-panel">
        <div style="
            color: #FFFFFF;
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 6px;
        ">
            Новая задача
        </div>
        <div style="
            color: #8EA5C9;
            font-size: 13px;
        ">
            Введите условие или загрузите фотографию.
        </div>
    </div>
    """, unsafe_allow_html=True)

   
    uploaded_file = st.file_uploader(
        "Загрузить фотографию задачи",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        st.image(
            uploaded_file,
            caption="Загруженная фотография",
            width=300
        )

        if st.button("Распознать задачу на фотографии"):
            try:
                with st.spinner("Лемма распознаёт математическое условие..."):
                    recognized_text = recognize_image(
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )

                st.session_state["recognized_text"] = recognized_text
                st.rerun()

            except Exception as error:
                st.error("Не удалось распознать фотографию.")
                st.exception(error)

    if "recognized_text" in st.session_state:
        problem = st.text_area(
            "Проверь и при необходимости исправь условие",
            value=st.session_state["recognized_text"],
            height=180,
            key="recognized_problem"
        )
    else:
        problem = st.text_area(
            "Условие задачи",
            height=180,
            placeholder="Например: Решите уравнение x² - 9 = 0...",
            label_visibility="collapsed"
        )

    st.write("")

    if st.button("✦  РЕШИТЬ ЗАДАЧУ", use_container_width=True):

        if not problem.strip():
            st.warning("Сначала введи условие математической задачи.")

        else:
            try:
                with st.spinner(
                    "Лемма решает задачу и проверяет доказательство..."
                ):
                    result = run_agent(problem)

                st.success("Обработка задачи завершена.")

                st.markdown("## Результаты решения")

                with st.expander("01 — Решение Solver", expanded=True):
                    render_math_markdown(result["solution"])

                with st.expander("02 — Независимая проверка Checker", expanded=True):
                    render_math_markdown(result["report"])

                with st.expander("03 — Математическая проверка SymPy", expanded=True):

                    if result["math_result"] is not None:
                        st.code(
                            str(result["math_result"]),
                            language="python"
                        )
                    else:
                        st.warning(
                            result["math_error"]
                            or "Результат проверки SymPy отсутствует."
                        )

            except Exception as error:
                st.error("При решении задачи произошла ошибка.")
                st.exception(error)

    st.write("")
    st.markdown("### Как работает Лемма")


    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-number">01</div>
            <div class="feature-name">Solver</div>
            <div class="feature-description">
                Подробное решение и математическое доказательство.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-number">02</div>
            <div class="feature-name">Checker</div>
            <div class="feature-description">
                Независимая проверка логики и каждого шага.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-number">03</div>
            <div class="feature-name">SymPy</div>
            <div class="feature-description">
                Символьная проверка вычислений и корней.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ==================================================
# HISTORY
# ==================================================

elif page == "История решений":

    st.markdown("""
    <div class="hero-title">
        История <span class="gradient-text">решений.</span>
    </div>
    <div class="hero-subtitle">
        Все твои математические задачи в одном месте.
    </div>
    """, unsafe_allow_html=True)

    history = get_history()

    if not history:
        st.info("Пока нет сохранённых решений.")

    else:
        st.caption(f"Всего сохранено решений: {len(history)}")

        for item in history:

            with st.expander(
                f"Задача №{item['id']} — {item['created_at']}"
            ):

                st.markdown("### Условие")
                st.write(item["problem"])

                st.markdown("### Решение Solver")
                render_math_markdown(item["solution"])

                st.markdown("### Проверка Checker")
                render_math_markdown(
                    item["report"] or "Отчёт отсутствует."
                )

                st.markdown("### Проверка SymPy")

                if item["math_result"]:
                    st.code(item["math_result"], language="python")

                elif item["math_error"]:
                    st.warning(item["math_error"])

                else:
                    st.info("Математическая проверка не проводилась.")

                if st.button(
                    "Удалить решение",
                    key=f"delete_{item['id']}"
                ):
                    delete_solution(item["id"])
                    st.rerun()

        st.divider()

        if st.button("Очистить всю историю"):
            st.session_state["confirm_clear_history"] = True

        if st.session_state.get("confirm_clear_history", False):

            st.warning("Ты действительно хочешь удалить всю историю?")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Да, удалить всё", key="confirm_clear"):
                    clear_history()
                    st.session_state["confirm_clear_history"] = False
                    st.rerun()

            with col2:
                if st.button("Отмена", key="cancel_clear"):
                    st.session_state["confirm_clear_history"] = False
                    st.rerun()


# ==================================================
# ABOUT
# ==================================================

elif page == "О приложении":

    st.markdown("""
    <div class="hero-title">
        О проекте <span class="gradient-text">Лемма.</span>
    </div>
    <div class="hero-subtitle">
        Интеллектуальная система для решения математических задач.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Архитектура системы")

    st.markdown("""
    **01 — Solver**

    ИИ-модель самостоятельно решает задачу и подробно
    объясняет доказательство.

    **02 — Checker**

    Другая ИИ-модель независимо проверяет решение,
    ищет ошибки и пропущенные случаи.

    **03 — SymPy**

    Математический движок проверяет вычисления,
    корни и символьные выражения.

    **Наша цель**

    Не просто получать ответы, а строить обоснованные,
    подробные и проверяемые математические решения.
    """)
