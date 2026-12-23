# 🎬 PickPulse — Movie Recommendation System

**PickPulse** is a lightweight, content-based movie recommendation web app built with Python and Streamlit. Select a movie you enjoyed, customize your preferences in the sidebar, and get instant, similarity-based film suggestions wrapped in a warm, editorial beige UI. Link <https://pickpulse-recommender-fareesa20.streamlit.app/>

## ✨ Features
- **Instant Content-Based Recommendations:** Matches movies using genres, moods, and thematic tags.
- **Zero Heavy ML Dependencies:** Uses a pure-Python implementation of TF-IDF and cosine similarity (no `scikit-learn` or `torch` required), ensuring fast startup and smooth cross-platform deployment.
- **Interactive Sidebar Controls:** Choose how many recommendations to display (3–8) and filter results by genre/vibe.
- **Custom Warm Beige Aesthetic:** Styled with `.streamlit/config.toml`, custom CSS, Google Fonts (`Playfair Display` & `Inter`), genre pills, and match-strength bars.

## 🛠️ Tech Stack
- **Python 3**
- **Streamlit**
- **Pandas**

## 📁 Project Structure
```text
pickpulse-recommender/
├── .streamlit/
│   └── config.toml      # Warm beige theme configuration
├── app.py               # Main Streamlit app & recommendation engine
├── requirements.txt     # Minimal dependencies
└── README.md            # Project documentation
```
## 🚀 Run Locally

1. **Clone or download the repository:**
   ```bash
   git clone [https://github.com/ghous/pickpulse-recommender.git](https://github.com/ghous/pickpulse-recommender.git)
   cd pickpulse-recommender
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt

   ```

   3. **Launch the app:**
   ```bash
   streamlit run app.py
```
   

   ## 🧠 How It Works
PickPulse combines each film's genres and descriptive tags into a text corpus, converts them into TF-IDF vectors using pure Python, and computes cosine similarity between titles to rank the closest matches—all cached for snappy performance.

## 🌐 Deployment
Deployed with **Streamlit Community Cloud** directly from this GitHub repository.
