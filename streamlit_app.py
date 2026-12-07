import re
import uuid

import streamlit as st

import app


st.set_page_config(
    page_title="ShopWise",
    page_icon="S",
    layout="wide",
)

app.init_database()

if "session_id" not in st.session_state:
    st.session_state.session_id = "streamlit-" + uuid.uuid4().hex
if "messages" not in st.session_state:
    st.session_state.messages = []
if "matches" not in st.session_state:
    st.session_state.matches = []
if "sort_mode" not in st.session_state:
    st.session_state.sort_mode = "rating"
if "active_preferences" not in st.session_state:
    st.session_state.active_preferences = None

st.markdown(
    """
    <style>
    :html { background: #f4f1ea; }
    .stApp { background: #f4f1ea; color: #17231d; }
    [data-testid="stSidebar"] { background: #173f35; }
    [data-testid="stSidebar"] * { color: #f7faf8; }
    .block-container { max-width: 1180px; padding-top: 2.2rem; }
    h1, h2, h3 { color: #17231d; letter-spacing: 0; }
    [data-testid="stChatMessage"] { background: #ffffff; border: 1px solid #dfe5df; border-radius: 8px; }
    [data-testid="stForm"] { background: #ffffff; border: 1px solid #ccd8cf; border-radius: 8px; padding: 0.65rem; }
    [data-testid="stForm"] input { font-size: 1rem; }
    .product-card { background: #ffffff; border: 1px solid #dfe5df; border-radius: 8px; padding: 1rem; min-height: 190px; }
    .product-brand { color: #647269; font-size: 0.78rem; font-weight: 700; text-transform: uppercase; }
    .product-name { font-size: 1.1rem; font-weight: 750; margin: 0.2rem 0 0.8rem; }
    .product-price { color: #173f35; font-size: 1.25rem; font-weight: 800; }
    .product-rating { float: right; color: #8a5c12; font-weight: 750; }
    .product-details { color: #526158; line-height: 1.45; margin-top: 0.8rem; }
    .preference-chip { display: inline-block; background: #dde9e2; color: #173f35; border-radius: 999px; padding: 0.35rem 0.65rem; margin: 0.2rem; font-size: 0.82rem; }
    [data-testid="stSidebar"] [data-testid="stButton"] button { background: #2f6b5b !important; color: #ffffff !important; border: 1px solid #f7faf8 !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] button p { color: #ffffff !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover { background: #3e806d !important; color: #ffffff !important; border-color: #ffffff !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover p { color: #ffffff !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("ShopWise")
    st.caption("Conversational catalogue advisor")

    preferences = st.session_state.active_preferences
    st.subheader("Active preferences")
    if preferences and any(value is not None for value in preferences.values()):
        labels = {
            "category": "Category",
            "brand": "Brand",
            "brands": "Brands",
            "max_price": "Maximum price",
            "min_price": "Minimum price",
            "min_rating": "Minimum rating",
        }
        for key, value in preferences.items():
            if value is not None:
                if key == "ranking_mode":
                    continue
                if key in {"max_price", "min_price"}:
                    value = f"INR {value:,.0f}"
                elif key == "brands":
                    value = " and ".join(value)
                st.markdown(f'<span class="preference-chip">{labels[key]}: {value}</span>', unsafe_allow_html=True)
    else:
        st.write("No preferences set")
    if st.session_state.sort_mode == "cheapest":
        st.markdown('<span class="preference-chip">Ranking: cheapest first</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="preference-chip">Ranking: rating first</span>', unsafe_allow_html=True)

    st.divider()
    if st.button("Start over", use_container_width=True, key="start_over"):
        app.save_preference(
            st.session_state.session_id,
            {"category": None, "max_price": None, "min_price": None, "brand": None, "brands": None, "min_rating": None, "ranking_mode": "rating"},
        )
        st.session_state.messages = []
        st.session_state.matches = []
        st.session_state.sort_mode = "rating"
        st.session_state.active_preferences = None
        st.rerun()

    st.markdown("### Try asking")
    st.write("Find a laptop under 60000")
    st.write("I prefer Dell")
    st.write("Only options rated at least 4.5")
    st.write("Find the cheapest laptop")

main_col, results_col = st.columns([1.12, 0.88], gap="large")

with main_col:
    st.title("Find the right product")
    st.caption("Describe what you need. Your constraints stay active during this conversation.")

    with st.form("product_search", clear_on_submit=True):
        prompt_columns = st.columns([5, 1])
        with prompt_columns[0]:
            prompt = st.text_input(
                "Search",
                placeholder="Example: Find a laptop under 60000",
                label_visibility="collapsed",
            )
        with prompt_columns[1]:
            submitted = st.form_submit_button("Search", use_container_width=True)

    if submitted and prompt.strip():
        query = prompt.strip()
        if re.search(r"\b(cheapest|lowest[- ]priced|least expensive)\b", query.lower()):
            st.session_state.sort_mode = "cheapest"
        elif re.search(r"\b(best|top[- ]rated|highest[- ]rated|rating|rated)\b", query.lower()):
            st.session_state.sort_mode = "rating"

        st.session_state.messages.append({"role": "user", "content": query})
        try:
            preferences, matches = app.filter_catalogue(query, st.session_state.session_id)
        except ValueError:
            matches = []
        else:
            st.session_state.active_preferences = preferences
            if st.session_state.sort_mode == "cheapest":
                matches.sort(key=lambda product: (product["price"], -product["rating"]))
            else:
                matches.sort(key=lambda product: (product["rating"], -product["price"]), reverse=True)
        st.session_state.matches = matches
        if st.session_state.sort_mode == "cheapest":
            from app import format_response
            response = format_response(preferences, matches)
        else:
            response = app.format_response(preferences, matches)
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

    if st.session_state.messages:
        latest_messages = st.session_state.messages[-2:]
        st.markdown("### Latest response")
        for message in latest_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        earlier_messages = st.session_state.messages[:-2]
        if earlier_messages:
            st.markdown("### Earlier conversation")
            earlier_turns = [
                earlier_messages[index:index + 2]
                for index in range(0, len(earlier_messages), 2)
            ]
            for turn in reversed(earlier_turns):
                for message in turn:
                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])

with results_col:
    st.subheader("Current matches")

    matches = st.session_state.matches

    if not matches:
        st.info("Ask in the chat to see matching products.")
    else:
        for product in matches:
            st.markdown(
                f"""
                <div class="product-card">
                    <div class="product-brand">{product['brand']}</div>
                    <div class="product-name">{product['name']}<span class="product-rating">{product['rating']} / 5</span></div>
                    <div class="product-price">INR {product['price']:,.0f}</div>
                    <div class="product-details">{product['details']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
