from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = BASE_DIR / "outputs" / "analysis_results.json"
NOTEBOOK_PATH = BASE_DIR / "midjourney_analysis.ipynb"


st.set_page_config(
    page_title="Midjourney Dataset Analysis",
    page_icon="MJ",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_results() -> dict:
    if not RESULTS_PATH.exists():
        raise FileNotFoundError(f"Results file not found: {RESULTS_PATH}")
    return json.loads(RESULTS_PATH.read_text())


def as_count_df(items: dict | list, key_name: str, value_name: str) -> pd.DataFrame:
    if isinstance(items, dict):
        rows = list(items.items())
    else:
        rows = items
    return pd.DataFrame(rows, columns=[key_name, value_name])


def format_int(value: int | float) -> str:
    return f"{int(value):,}".replace(",", " ")


def format_pct(value: float) -> str:
    return f"{value:.1%}"


def metric_card(label: str, value: str, helper: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-helper">{helper}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str,
    horizontal: bool = True,
):
    data = df.copy()
    chart_bg = "#111827"
    chart_grid = "rgba(226, 232, 240, 0.12)"
    chart_text = "#e5e7eb"
    if horizontal:
        data = data.sort_values(x, ascending=True)
        max_value = data[x].max() if not data.empty else 0
        fig = px.bar(
            data,
            x=x,
            y=y,
            orientation="h",
            title=title,
            text=x,
            color_discrete_sequence=[color],
        )
        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(color=chart_text, size=12),
            cliponaxis=False,
        )
        fig.update_layout(xaxis_title="", yaxis_title="")
        fig.update_xaxes(range=[0, max_value * 1.18])
    else:
        max_value = data[y].max() if not data.empty else 0
        fig = px.bar(
            data,
            x=x,
            y=y,
            title=title,
            text=y,
            color_discrete_sequence=[color],
        )
        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(color=chart_text, size=12),
            cliponaxis=False,
        )
        fig.update_layout(xaxis_title="", yaxis_title="")
        fig.update_yaxes(range=[0, max_value * 1.18])
    fig.update_layout(
        height=410,
        margin=dict(l=16, r=72, t=62, b=36),
        paper_bgcolor=chart_bg,
        plot_bgcolor=chart_bg,
        font=dict(family="Inter, Arial, sans-serif", color=chart_text),
        title_font=dict(size=18, color="#f8fafc"),
        showlegend=False,
        uniformtext_minsize=10,
        uniformtext_mode="show",
    )
    fig.update_xaxes(showgrid=True, gridcolor=chart_grid, zeroline=False, tickfont=dict(color=chart_text))
    fig.update_yaxes(showgrid=False, zeroline=False, tickfont=dict(color=chart_text))
    return fig


st.markdown(
    """
    <style>
    :root {
        --ink: #f8fafc;
        --muted: #a8b3c2;
        --line: #263244;
        --panel: #111827;
        --panel-2: #0f172a;
        --soft: #172033;
        --teal: #2dd4bf;
        --blue: #60a5fa;
        --amber: #f59e0b;
        --rose: #fb7185;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1240px;
    }
    .stApp {
        background:
            radial-gradient(circle at 18% 8%, rgba(45, 212, 191, 0.14), transparent 30%),
            radial-gradient(circle at 82% 0%, rgba(96, 165, 250, 0.12), transparent 28%),
            #070b12;
        color: var(--ink);
    }
    [data-testid="stSidebar"] {
        background: #0b1220;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] * {
        color: var(--ink);
    }
    h1, h2, h3 {
        letter-spacing: 0;
        color: var(--ink);
    }
    .hero {
        position: relative;
        z-index: 3;
        background: linear-gradient(135deg, rgba(17, 24, 39, 0.98), rgba(15, 23, 42, 0.96));
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 1.2rem 1.3rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 16px 42px rgba(0, 0, 0, 0.32);
    }
    .eyebrow {
        display: inline-flex;
        align-items: center;
        width: fit-content;
        color: #ccfbf1;
        background: rgba(20, 184, 166, 0.16);
        border: 1px solid rgba(45, 212, 191, 0.42);
        border-radius: 999px;
        padding: .25rem .55rem;
        font-weight: 700;
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: .08em;
        margin-bottom: .75rem;
    }
    .hero-title {
        color: var(--ink);
        font-size: 2.35rem;
        line-height: 1.08;
        font-weight: 760;
        margin-bottom: .55rem;
    }
    .hero-copy {
        color: var(--muted);
        font-size: 1.05rem;
        max-width: 880px;
    }
    .metric-card {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 1rem 1.05rem;
        min-height: 134px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.22);
    }
    .metric-label {
        color: var(--muted);
        font-size: .82rem;
        font-weight: 650;
        margin-bottom: .55rem;
    }
    .metric-value {
        color: var(--ink);
        font-size: 1.9rem;
        line-height: 1.1;
        font-weight: 760;
        white-space: nowrap;
    }
    .metric-helper {
        color: var(--muted);
        font-size: .82rem;
        line-height: 1.35;
        margin-top: .55rem;
    }
    .insight {
        border-left: 4px solid var(--teal);
        background: rgba(20, 184, 166, 0.12);
        padding: .9rem 1rem;
        border-radius: 0 8px 8px 0;
        color: #d6fff9;
        margin: .4rem 0 1rem 0;
    }
    .section-note {
        color: var(--muted);
        font-size: .96rem;
        line-height: 1.55;
    }
    div[data-testid="stMetric"] {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: .85rem 1rem;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.22);
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricLabel"],
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-weight: 650;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"],
    div[data-testid="stMetric"] [data-testid="stMetricValue"] div {
        color: var(--ink) !important;
        font-weight: 760;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 8px;
    }
    div[data-testid="stPlotlyChart"] {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: .35rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: .35rem;
        border-bottom: 1px solid var(--line);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--muted);
        border-radius: 8px 8px 0 0;
    }
    .stTabs [aria-selected="true"] {
        color: var(--ink) !important;
        background: var(--panel) !important;
    }
    .stMarkdown, .stText, p, li, span {
        color: inherit;
    }
    div[data-testid="stDataFrame"] {
        background: var(--panel);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


results = load_results()

event_df = as_count_df(results["event_counts"], "event", "count")
aspect_df = as_count_df(results["top_aspect_ratios"], "aspect_ratio", "image_events")
strict_animals_df = as_count_df(results["top_animals_strict"], "animal", "grid_prompts")
broad_animals_df = as_count_df(results["top_animals_broad"], "animal_or_creature", "grid_prompts")
attempt_df = as_count_df(results["attempt_distribution_head"], "attempts", "sessions")
attempt_df["attempts"] = attempt_df["attempts"].astype(int)
feature_df = pd.DataFrame(results["feature_comparison"]).T.reset_index(names="group")


with st.sidebar:
    st.header("Навигация")
    st.caption("Dashboard")
    st.divider()
    st.caption("Источник")
    st.write("`data/*.json`")
    st.write("`outputs/analysis_results.json`")
    st.divider()
    mode = st.radio(
        "Животные",
        ["Строгий список", "С мифическими существами"],
        help="Dragon, unicorn и phoenix вынесены отдельно, потому что это не реальные животные.",
    )
    show_method = st.toggle("Показать методологию", value=True)


st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">Midjourney Discord Export</div>
        <div class="hero-title">Какие изображения генерировали пользователи и как быстро добивались результата</div>
        <div class="hero-copy">
            Анализ датасета Midjourney: животные в промптах, соотношения сторон изображений,
            успешные сессии и различия между пользователями, которые приняли первый результат,
            и теми, кто долго итеративно менял запросы.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


top_animal = strict_animals_df.iloc[0]
top_aspect = aspect_df.iloc[0]
col1, col2, col3, col4 = st.columns(4)
with col1:
    metric_card(
        "Всего сообщений",
        format_int(results["messages_total"]),
        "Уникальные Discord messages после разворачивания JSON.",
    )
with col2:
    metric_card(
        "Image events",
        format_int(results["image_events"]),
        "События grid и upscale с изображениями.",
    )
with col3:
    metric_card(
        "Топ животное",
        str(top_animal["animal"]),
        f"{format_int(top_animal['grid_prompts'])} первичных grid-промптов.",
    )
with col4:
    metric_card(
        "Топ aspect ratio",
        str(top_aspect["aspect_ratio"]),
        f"{format_int(top_aspect['image_events'])} изображений/событий.",
    )

st.markdown(
    f"""
    <div class="insight">
        Главный вывод: квадратный формат <b>{top_aspect["aspect_ratio"]}</b> доминирует,
        а среди реальных животных чаще всего встречается <b>{top_animal["animal"]}</b>.
        В успешных сессиях <b>{format_pct(results["first_try_session_share"])}</b> случаев дошли до upscale после первой генерации.
    </div>
    """,
    unsafe_allow_html=True,
)


tab_overview, tab_animals, tab_success, tab_method = st.tabs(
    ["Обзор", "Животные и форматы", "Успех и итерации", "Метод"]
)

with tab_overview:
    left, right = st.columns([1.05, 1])
    with left:
        st.plotly_chart(
            bar_chart(event_df, "count", "event", "Типы событий в датасете", "#0f766e"),
            width="stretch",
        )
    with right:
        st.plotly_chart(
            bar_chart(
                aspect_df.head(8),
                "aspect_ratio",
                "image_events",
                "Топ aspect ratios",
                "#2563eb",
                horizontal=False,
            ),
            width="stretch",
        )

    st.subheader("Итоговые числа")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Успешные сессии", format_int(results["successful_sessions_observed"]))
    c2.metric("Успешные пользователи", format_int(results["successful_users_observed"]))
    c3.metric("С первого раза", format_int(results["first_try_sessions"]))
    c4.metric("Среднее попыток", f"{results['avg_attempts_to_success']:.2f}")

with tab_animals:
    animals_source = broad_animals_df if mode == "С мифическими существами" else strict_animals_df
    name_col = animals_source.columns[0]
    left, right = st.columns([1.1, 0.9])
    with left:
        st.plotly_chart(
            bar_chart(
                animals_source.head(10),
                "grid_prompts",
                name_col,
                "Топ животных в первичных генерациях",
                "#b45309",
            ),
            width="stretch",
        )
    with right:
        st.markdown("### Таблица")
        st.dataframe(
            animals_source.head(10),
            width="stretch",
            hide_index=True,
            column_config={
                name_col: st.column_config.TextColumn("Животное"),
                "grid_prompts": st.column_config.NumberColumn("Grid-промпты", format="%d"),
            },
        )
        st.markdown(
            """
            <div class="section-note">
            Подсчет идет по первичным grid-промптам, а не по upscale, чтобы одно выбранное изображение
            не переучитывало животное несколько раз.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Соотношения сторон")
    st.dataframe(
        aspect_df,
        width="stretch",
        hide_index=True,
        column_config={
            "aspect_ratio": st.column_config.TextColumn("Aspect ratio"),
            "image_events": st.column_config.NumberColumn("Image events", format="%d"),
        },
    )

with tab_success:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Сессии с upscale", format_int(results["successful_sessions_observed"]))
    c2.metric("С первого раза", format_pct(results["first_try_session_share"]))
    c3.metric("Пользователей с first try", format_int(results["first_try_users"]))
    c4.metric("Медиана попыток", f"{results['median_attempts_to_success']:.0f}")

    left, right = st.columns([1.1, 0.9])
    with left:
        st.plotly_chart(
            bar_chart(
                attempt_df,
                "attempts",
                "sessions",
                "Сколько grid-запросов нужно до первого upscale",
                "#be123c",
                horizontal=False,
            ),
            width="stretch",
        )
    with right:
        st.markdown("### Распределение попыток")
        st.dataframe(
            attempt_df,
            width="stretch",
            hide_index=True,
            column_config={
                "attempts": st.column_config.NumberColumn("Попыток", format="%d"),
                "sessions": st.column_config.NumberColumn("Сессий", format="%d"),
            },
        )

    st.subheader("Чем отличаются пользователи с малым и большим числом изменений")
    pretty_features = feature_df.copy()
    pretty_features["group"] = pretty_features["group"].replace(
        {
            "first_try_or_low_change": "С первого раза",
            "many_changes_4plus": "4+ попытки",
        }
    )
    st.dataframe(
        pretty_features,
        width="stretch",
        hide_index=True,
        column_config={
            "group": st.column_config.TextColumn("Группа"),
            "sessions": st.column_config.NumberColumn("Сессии", format="%.0f"),
            "avg_attempts": st.column_config.NumberColumn("Среднее попыток", format="%.2f"),
            "avg_prompt_change": st.column_config.NumberColumn("Среднее изменение промпта", format="%.3f"),
            "avg_prompt_len_words": st.column_config.NumberColumn("Слов в первом промпте", format="%.1f"),
            "uses_ar_rate": st.column_config.ProgressColumn("Доля с --ar", min_value=0, max_value=1, format="%.1%"),
            "uses_image_ref_rate": st.column_config.ProgressColumn("Доля image ref", min_value=0, max_value=1, format="%.1%"),
            "uses_style_words_rate": st.column_config.ProgressColumn("Style words", min_value=0, max_value=1, format="%.1%"),
            "uses_negative_weight_rate": st.column_config.ProgressColumn("Negative weights", min_value=0, max_value=1, format="%.1%"),
        },
    )
    st.markdown(
        """
        <div class="section-note">
        Группа с 4+ попытками начинает с более длинных промптов, чаще задает aspect ratio
        и чаще использует style/quality-слова. Это похоже на более целевую итерацию:
        пользователь уточняет стиль, композицию и формат до выбора результата.
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_method:
    if show_method:
        st.subheader("Критерий успеха")
        st.write(
            "В данных нет явной оценки удовлетворенности, поэтому успех определяется через наблюдаемое действие "
            "`upscale`: пользователь выбрал один вариант из сетки и запросил финальное увеличение. "
            "Это воспроизводимый прокси для результата, который оказался достаточно хорошим."
        )
        st.subheader("Как считались попытки")
        st.write(
            "События одного пользователя сортируются по времени. Последовательность похожих промптов считается одной "
            "сессией. Новая сессия начинается, если прошло больше 6 часов или similarity между токенами промпта и "
            "текущей сессией падает ниже порога. Попытки считаются как количество `grid`-генераций до первого `upscale`."
        )
        st.subheader("Почему так")
        st.write(
            "Скачать и классифицировать все изображения тяжелее и менее воспроизводимо. В JSON уже есть текстовые "
            "промпты, размеры изображений и явные действия пользователя. Поэтому для животных используется словарь "
            "по промптам, для aspect ratio — фактические размеры attachment, для успеха — действие upscale."
        )
        st.subheader("Ограничения")
        st.write(
            "Эвристика не знает внутренний intent пользователя идеально. Пользователь мог сделать upscale не потому, "
            "что полностью доволен, а чтобы проверить деталь. И наоборот, мог быть доволен grid без upscale. "
            "Поэтому метрики нужно читать как наблюдаемое поведение в интерфейсе Midjourney, а не как абсолютную "
            "психологическую удовлетворенность."
        )
        if NOTEBOOK_PATH.exists():
            with open(NOTEBOOK_PATH, "rb") as notebook_file:
                st.download_button(
                    "Скачать notebook",
                    notebook_file,
                    file_name="midjourney_analysis.ipynb",
                    mime="application/x-ipynb+json",
                )
    else:
        st.info("Включите переключатель в сайдбаре, чтобы показать методологию.")
