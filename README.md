# VeriNews: Fake News Detection System

VeriNews is a machine learning-based Fact Checker and Fake News Detection system built using Python, Natural Language Processing (NLP), Scikit-Learn, and Flask. It provides a premium dark glassmorphism dashboard that allows users to analyze articles in real-time, inspect crawlable URL text content, and compare performance metrics between multiple machine learning classifiers.

---

## 🌟 Key Features

1. **Dual Fact-Checking Interfaces**:
   - **Paste Article Text**: Input any block of news text directly for evaluation.
   - **Scrape Website URL**: Paste a link to any web news article. The backend automatically crawls and extracts the text content before running prediction models.
2. **Multi-Model Machine Learning Core**:
   - **Logistic Regression**: High-speed, linear classification (recommended champion).
   - **Naive Bayes (MultinomialNB)**: Probability-based model suited for sparse word-frequency metrics.
   - **Random Forest Classifier**: Decision tree ensemble delivering highly robust and generalized results.
3. **Animated Confidence Gauge**: Renders real-time classification probability using an animated SVG gauge.
4. **Interactive Dashboard**: Features embedded visual graphics representing comparative validation accuracy scores and confusion matrices.
5. **Search Log Auditing**: Tracks all evaluations in a local SQLite database history log, allowing dynamic keyword searches and bulk wipes.
6. **Streaming CSV Reports**: Export your prediction log history as a professional CSV report sheet with a single click.

---

## 🛠️ Architecture & Tech Stack

| Layer | Technologies Used |
|---|---|
| **Language** | Python 3 |
| **Backend Framework** | Flask (Python Web Server) |
| **NLP Preprocessing** | NLTK (Stopwords & Tokenization), Regex, String translations |
| **ML & Feature Extraction** | Scikit-learn (TF-IDF Vectorizer, Logistic Regression, Naive Bayes, Random Forest), Joblib |
| **Visualization Charts** | Matplotlib, Seaborn (Confusion matrices, Accuracy bar charts) |
| **Database Log** | SQLite3 |
| **Frontend Layout** | HTML5, CSS3 Variables (Glassmorphism), Vanilla JavaScript, FontAwesome Icons, Google Fonts (Inter, Outfit) |

---

## 📂 Directory Structure

```text
FakeNewsDetection/
│
├── dataset/                     # Local CSV datasets
│   ├── Fake.csv                 # Preprocessed fake news articles
│   └── True.csv                 # Preprocessed real news articles
│
├── models/                      # Saved serialized model binaries
│   ├── vectorizer.pkl           # Fitted TF-IDF Vectorizer
│   ├── logistic_regression.pkl  # Trained Logistic Regression
│   ├── naive_bayes.pkl          # Trained Naive Bayes
│   └── random_forest.pkl        # Trained Random Forest
│
├── templates/                   # Jinja2 HTML Layout Page templates
│   ├── base.html                # Sidebar master layout frame
│   ├── index.html               # Prediction analyzer hub
│   ├── dashboard.html           # Performance dashboard & heatmaps
│   ├── compare.html             # Champion recommended details
│   └── history.html             # CSV downloads and db log audits
│
├── static/                      # Web Assets & Generated Visualizations
│   ├── css/style.css            # Dark premium stylesheet
│   ├── js/main.js               # Predictor UI interactions JS
│   ├── charts/                  # Rendered Matplotlib PNG graphics
│   └── model_metrics.json       # Numerical evaluation parameters
│
├── app.py                       # Main Flask web route listener
├── model.py                     # Machine learning classifiers compiler
├── preprocessor.py              # Text cleaning NLP functions
├── database.py                  # SQLite logging connector
├── generate_dataset.py          # Synthetic dataset generator
├── train_model.py               # Models fitting & chart plotter script
├── requirements.txt             # Required python packages
└── run.bat                      # One-click Windows setup launcher
```

---

## 🚀 Setup & Launch Instructions

### Method 1: Automatic Setup (Recommended for Windows)
1. Double-click the **`run.bat`** file in the root directory.
2. The script will automatically configure your Python virtual environment (`venv`), install package dependencies from `requirements.txt`, run the dataset generator, train the classification models, and start the web host.
3. Open your web browser and go to: **`http://127.0.0.1:5000`**

### Method 2: Manual Terminal Setup
1. Open your terminal inside the project directory:
   ```bash
   # Create a virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   call venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```
2. Generate synthetic data and fit model weights:
   ```bash
   python train_model.py
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Access the web app in your browser at `http://localhost:5000`.

---

## 📈 ML Training Parameters

The models are pre-trained on text articles using a TF-IDF Vectorizer (`ngram_range=(1, 2)`, max 5000 features). 
To evaluate accuracy parameters, view the **Dashboard** and **Compare Models** pages directly in the running application interface.

---

## 🛡️ License
This project is open-source and available under the MIT License.
