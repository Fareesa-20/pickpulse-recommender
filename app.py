from collections import Counter
import math
import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="PickPulse — Movie Recommender",
    page_icon="🎬",
    layout="centered",
)

# --- Aesthetic Warm Beige Styling + Google Fonts ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@600;700&display=swap');

        .stApp {
            background-color: #F6F1EA;
            color: #2E251F;
            font-family: 'Inter', sans-serif;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #EDE5DA;
            border-right: 1px solid #DFD5C7;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span {
            color: #2E251F !important;
        }
        .sidebar-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.55rem;
            font-weight: 700;
            color: #2E251F;
            margin-bottom: 0.25rem;
        }
        .sidebar-sub {
            font-size: 0.85rem;
            color: #706256;
            margin-bottom: 1.2rem;
        }

        /* Hero Header */
        .hero-title {
            font-family: 'Playfair Display', serif;
            font-size: 2.6rem;
            font-weight: 700;
            color: #2E251F;
            margin: 0;
            line-height: 1.15;
        }
        .hero-sub {
            font-size: 1.02rem;
            color: #6B5D51;
            margin-top: 0.4rem;
            margin-bottom: 1.8rem;
        }
        .section-heading {
            font-family: 'Playfair Display', serif;
            font-size: 1.55rem;
            font-weight: 600;
            color: #2E251F;
            margin: 1.6rem 0 1rem 0;
        }

        /* Recommendation Cards */
        .rec-card {
            background-color: #FFFDF9;
            border: 1px solid #E4DBD0;
            border-radius: 16px;
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 14px rgba(46, 37, 31, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        .rec-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 22px rgba(46, 37, 31, 0.08);
        }
        .rec-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 1rem;
            margin-bottom: 0.5rem;
        }
        .rec-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.25rem;
            font-weight: 700;
            color: #2E251F;
            margin: 0;
        }
        .match-badge {
            font-size: 0.78rem;
            font-weight: 600;
            color: #6B4F37;
            background-color: #EFE6D8;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            white-space: nowrap;
        }
        .pill-row {
            margin-bottom: 0.6rem;
        }
        .genre-pill {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 500;
            color: #5C4E42;
            background-color: #F4EDE3;
            border: 1px solid #E5DBCE;
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            margin-right: 0.35rem;
        }
        .rec-desc {
            font-size: 0.94rem;
            color: #5A4D43;
            line-height: 1.5;
            margin: 0 0 0.75rem 0;
        }
        .match-bar-bg {
            width: 100%;
            height: 6px;
            background-color: #EFE8DE;
            border-radius: 999px;
            overflow: hidden;
        }
        .match-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #B5977B, #8C6E54);
            border-radius: 999px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Sidebar Controls ---
with st.sidebar:
    st.markdown('<p class="sidebar-title">Preferences</p>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-sub">Tailor your next watch.</p>', unsafe_allow_html=True)
    top_n = st.slider("Number of recommendations", min_value=3, max_value=8, value=5)
    genre_filter = st.selectbox(
        "Vibe / genre filter",
        ["All", "Sci-Fi", "Thriller", "Drama", "Comedy", "Animation", "Action"],
    )
    st.markdown("---")
    st.caption("PickPulse uses content-based similarity to match moods, genres, and themes.")


@st.cache_data
def load_catalog() -> pd.DataFrame:
    rows = [
        ("Inception", "Sci-Fi Thriller", "Dream heist mind-bending action corporate espionage"),
        ("Interstellar", "Sci-Fi Drama", "Space exploration wormhole time relativity survival"),
        ("The Dark Knight", "Action Thriller", "Gotham vigilante crime chaos moral dilemma"),
        ("Arrival", "Sci-Fi Drama", "Linguist alien communication time memory suspense"),
        ("Knives Out", "Comedy Thriller", "Detective murder mystery manor family secrets"),
        ("Parasite", "Drama Thriller", "Class divide dark satire family infiltration twist"),
        ("Spirited Away", "Animation Drama", "Fantasy bathhouse spirits coming-of-age adventure"),
        ("Spider-Man: Into the Spider-Verse", "Animation Action", "Multiverse heroes comic art style teamwork"),
        ("Mad Max: Fury Road", "Action Sci-Fi", "Wasteland chase survival rebellion high octane"),
        ("Whiplash", "Drama", "Jazz drummer obsessive mentor perfection ambition"),
        ("The Grand Budapest Hotel", "Comedy Drama", "Symmetrical hotel concierge heist quirky charm"),
        ("Blade Runner 2049", "Sci-Fi Thriller", "Neo-noir replicants memory identity rain"),
        ("Everything Everywhere All at Once", "Sci-Fi Comedy", "Multiverse laundromat family absurd emotional action"),
        ("Shutter Island", "Thriller Drama", "Asylum island investigation memory psychological twist"),
        ("Toy Story", "Animation Comedy", "Living toys friendship rivalry childhood nostalgia"),
        ("Heat", "Action Thriller", "Bank robbery detective criminal cat-and-mouse"),
        ("Dune: Part Two", "Sci-Fi Action", "Desert planet prophecy sandworms political war"),
        ("Get Out", "Thriller", "Social horror hypnosis estate suspense twist"),
        ("La La Land", "Drama Comedy", "Jazz pianist actress romance Hollywood dreams"),
        ("WALL-E", "Animation Sci-Fi", "Lonely robot cleanup space romance ecology"),
    ]
    df = pd.DataFrame(rows, columns=["title", "genres", "tags"])
    df["corpus"] = df["genres"] + " " + df["tags"]
    return df


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "or", "that",
    "the", "to", "was", "were", "will", "with",
}


@st.cache_data
def build_similarity_matrix(corpus_list: list[str]) -> list[list[float]]:
    tokenized = [
        [tok for tok in re.findall(r"[a-z0-9]+", text.lower()) if tok not in STOP_WORDS]
        for text in corpus_list
    ]
    doc_count = len(tokenized)

    df_counts = Counter()
    for tokens in tokenized:
        for term in set(tokens):
            df_counts[term] += 1

    vectors = []
    for tokens in tokenized:
        tf = Counter(tokens)
        weights = {}
        for term, count in tf.items():
            idf = math.log((1 + doc_count) / (1 + df_counts[term])) + 1.0
            weights[term] = count * idf
        norm = math.sqrt(sum(w * w for w in weights.values())) or 1.0
        vectors.append({term: w / norm for term, w in weights.items()})

    matrix = []
    for vec_a in vectors:
        row = []
        for vec_b in vectors:
            smaller, larger = (vec_a, vec_b) if len(vec_a) <= len(vec_b) else (vec_b, vec_a)
            score = sum(val * larger.get(term, 0.0) for term, val in smaller.items())
            row.append(score)
        matrix.append(row)
    return matrix


df = load_catalog()
sim_matrix = build_similarity_matrix(df["corpus"].tolist())

# --- Main Content ---
st.markdown('<h1 class="hero-title">PickPulse</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-sub">Select a film you loved and discover curated matches with a similar vibe.</p>',
    unsafe_allow_html=True,
)

selected_title = st.selectbox("Select a movie you enjoyed", df["title"].tolist())
selected_idx = df.index[df["title"] == selected_title][0]

scores = sorted(enumerate(sim_matrix[selected_idx]), key=lambda x: x[1], reverse=True)

recs = []
for idx, score in scores:
    if idx == selected_idx:
        continue
    row = df.iloc[idx]
    if genre_filter != "All" and genre_filter.lower() not in row["genres"].lower():
        continue
    recs.append((row, score))
    if len(recs) == top_n:
        break

st.markdown(
    f'<h2 class="section-heading">Because you liked <em>{selected_title}</em></h2>',
    unsafe_allow_html=True,
)

if not recs:
    st.info("No matches under that genre filter—try switching it to **All**.")
else:
    max_score = max(score for _, score in recs) or 1.0
    for row, score in recs:
        match_pct = int(round(score * 100))
        bar_width = max(18, int(round((score / max_score) * 100)))
        pills_html = "".join(
            f'<span class="genre-pill">{g}</span>' for g in row["genres"].split()
        )
        st.markdown(
            f"""
            <div class="rec-card">
                <div class="rec-header">
                    <p class="rec-title">{row["title"]}</p>
                    <span class="match-badge">{match_pct}% match</span>
                </div>
                <div class="pill-row">{pills_html}</div>
                <p class="rec-desc">{row["tags"].capitalize()}.</p>
                <div class="match-bar-bg">
                    <div class="match-bar-fill" style="width: {bar_width}%;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )