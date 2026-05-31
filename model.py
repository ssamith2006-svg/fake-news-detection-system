import os
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from preprocessor import clean_text

MODEL_DIR = 'models'
os.makedirs(MODEL_DIR, exist_ok=True)

class FakeNewsModelManager:
    def __init__(self):
        self.vectorizer_path = os.path.join(MODEL_DIR, 'vectorizer.pkl')
        self.models = {
            'logistic_regression': {
                'class': LogisticRegression(max_iter=1000, random_state=42),
                'path': os.path.join(MODEL_DIR, 'logistic_regression.pkl')
            },
            'naive_bayes': {
                'class': MultinomialNB(),
                'path': os.path.join(MODEL_DIR, 'naive_bayes.pkl')
            },
            'random_forest': {
                'class': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
                'path': os.path.join(MODEL_DIR, 'random_forest.pkl')
            }
        }
        self.vectorizer = None
        self.loaded_models = {}

    def load_data(self):
        """Loads and pre-processes fake and true datasets."""
        if not os.path.exists('dataset/Fake.csv') or not os.path.exists('dataset/True.csv'):
            raise FileNotFoundError("Dataset files not found. Run generate_dataset.py first.")
            
        fake_df = pd.read_csv('dataset/Fake.csv')
        true_df = pd.read_csv('dataset/True.csv')
        
        # Label fake news as 0 and real news as 1
        fake_df['label'] = 0
        true_df['label'] = 1
        
        # Combine datasets
        combined_df = pd.concat([fake_df, true_df], ignore_index=True)
        # Drop duplicates
        combined_df = combined_df.drop_duplicates(subset=['text'])
        # Fill missing values
        combined_df['text'] = combined_df['text'].fillna('')
        combined_df['title'] = combined_df['title'].fillna('')
        
        # Combine title and text to enrich content
        combined_df['content'] = combined_df['title'] + " " + combined_df['text']
        
        return combined_df

    def train_and_evaluate(self):
        """Trains vectorizer and all models, evaluates them, and saves artifacts to disk."""
        df = self.load_data()
        
        print("Cleaning text data (this may take a few moments)...")
        df['cleaned_content'] = df['content'].apply(clean_text)
        
        # Filter empty articles
        df = df[df['cleaned_content'] != ""]
        
        X = df['cleaned_content']
        y = df['label']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        # Fit vectorizer
        print("Fitting TF-IDF Vectorizer...")
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
        X_train_vectorized = self.vectorizer.fit_transform(X_train)
        X_test_vectorized = self.vectorizer.transform(X_test)
        
        # Save vectorizer
        joblib.dump(self.vectorizer, self.vectorizer_path)
        
        metrics_summary = {}
        
        for name, model_info in self.models.items():
            print(f"Training {name} model...")
            clf = model_info['class']
            clf.fit(X_train_vectorized, y_train)
            
            # Save model
            joblib.dump(clf, model_info['path'])
            self.loaded_models[name] = clf
            
            # Predict and evaluate
            y_pred = clf.predict(X_test_vectorized)
            accuracy = accuracy_score(y_test, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
            cm = confusion_matrix(y_test, y_pred)
            
            metrics_summary[name] = {
                'accuracy': float(accuracy),
                'precision': float(precision),
                'recall': float(recall),
                'f1_score': float(f1),
                'confusion_matrix': cm.tolist()
            }
            
            print(f"{name} trained: Accuracy={accuracy:.4f}, F1={f1:.4f}")
            
        return metrics_summary

    def load_model_and_vectorizer(self, model_name):
        """Loads a specific model and vectorizer from disk for inference."""
        if not self.vectorizer:
            if not os.path.exists(self.vectorizer_path):
                raise FileNotFoundError("Vectorizer model not trained yet. Run train_model.py first.")
            self.vectorizer = joblib.load(self.vectorizer_path)
            
        if model_name not in self.loaded_models:
            model_path = self.models.get(model_name, {}).get('path')
            if not model_path or not os.path.exists(model_path):
                raise FileNotFoundError(f"Model '{model_name}' not trained yet. Run train_model.py first.")
            self.loaded_models[model_name] = joblib.load(model_path)
            
        return self.loaded_models[model_name], self.vectorizer

    def predict(self, text, model_name='logistic_regression'):
        """Predicts whether the text is real or fake using the chosen model."""
        model, vectorizer = self.load_model_and_vectorizer(model_name)
        
        # Preprocess text
        cleaned = clean_text(text)
        if not cleaned:
            return {
                'prediction': 'Unknown',
                'label': -1,
                'confidence': 0.0,
                'error': 'Text is too short or invalid after preprocessing.'
            }
            
        # Vectorize
        vectorized = vectorizer.transform([cleaned])
        
        # Predict label and confidence
        label = int(model.predict(vectorized)[0])
        prob = model.predict_proba(vectorized)[0]
        confidence = float(prob[label])
        
        prediction_label = "Real News" if label == 1 else "Fake News"
        
        return {
            'prediction': prediction_label,
            'label': label,
            'confidence': confidence,
            'probabilities': {
                'fake': float(prob[0]),
                'real': float(prob[1])
            }
        }
