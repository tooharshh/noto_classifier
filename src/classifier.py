import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from scipy.sparse import hstack
import joblib


class DualInputNotificationClassifier:
    
    def __init__(self):
        self.label_encoder = LabelEncoder()
        self.app_vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 1))
        self.text_vectorizer = TfidfVectorizer(max_features=2000, ngram_range=(1, 2), min_df=2)
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        )
    
    def prepare_text(self, df):
        titles = df['title'].fillna('')
        texts = df['text'].fillna('')
        return titles + ' ' + texts
    
    def fit(self, df):
        app_names = df['app_label'].fillna('unknown')
        notif_text = self.prepare_text(df)
        
        app_features = self.app_vectorizer.fit_transform(app_names)
        text_features = self.text_vectorizer.fit_transform(notif_text)
        X = hstack([app_features, text_features])
        
        y = self.label_encoder.fit_transform(df['label'])
        self.model.fit(X, y)
        return self
    
    def predict(self, df):
        app_names = df['app_label'].fillna('unknown')
        notif_text = self.prepare_text(df)
        
        app_features = self.app_vectorizer.transform(app_names)
        text_features = self.text_vectorizer.transform(notif_text)
        X = hstack([app_features, text_features])
        
        return self.label_encoder.inverse_transform(self.model.predict(X))
    
    def predict_proba(self, df):
        app_names = df['app_label'].fillna('unknown')
        notif_text = self.prepare_text(df)
        
        app_features = self.app_vectorizer.transform(app_names)
        text_features = self.text_vectorizer.transform(notif_text)
        X = hstack([app_features, text_features])
        
        return self.model.predict_proba(X)
    
    def evaluate(self, df):
        y_true = df['label']
        y_pred = self.predict(df)
        
        print("\nClassification Report:")
        print(classification_report(y_true, y_pred))
        
        print("\nConfusion Matrix:")
        labels = self.label_encoder.classes_
        cm = confusion_matrix(y_true, y_pred, labels=labels)
        print(pd.DataFrame(cm, index=labels, columns=labels))
        
        return y_pred
    
    def save(self, path):
        joblib.dump({
            'label_encoder': self.label_encoder,
            'app_vectorizer': self.app_vectorizer,
            'text_vectorizer': self.text_vectorizer,
            'model': self.model
        }, path)
    
    @classmethod
    def load(cls, path):
        components = joblib.load(path)
        classifier = cls()
        classifier.label_encoder = components['label_encoder']
        classifier.app_vectorizer = components['app_vectorizer']
        classifier.text_vectorizer = components['text_vectorizer']
        classifier.model = components['model']
        return classifier


def analyze_app_importance(df, clf):
    app_names = df['app_label'].unique()
    app_df = pd.DataFrame({'app_label': app_names, 'title': '', 'text': ''})
    
    probs = clf.predict_proba(app_df)
    
    results = pd.DataFrame({
        'app': app_names,
        'critical': probs[:, list(clf.label_encoder.classes_).index('critical')],
        'important': probs[:, list(clf.label_encoder.classes_).index('important')],
        'not important': probs[:, list(clf.label_encoder.classes_).index('not important')]
    })
    
    print("\nTop apps likely to be CRITICAL:")
    print(results.nlargest(10, 'critical')[['app', 'critical']])
    
    print("\nTop apps likely to be IMPORTANT:")
    print(results.nlargest(10, 'important')[['app', 'important']])


def cross_validate(df, n_splits=5):
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    
    accuracies = []
    for fold, (train_idx, val_idx) in enumerate(skf.split(df, df['label'])):
        train_df = df.iloc[train_idx]
        val_df = df.iloc[val_idx]
        
        clf = DualInputNotificationClassifier()
        clf.fit(train_df)
        
        y_pred = clf.predict(val_df)
        accuracy = (y_pred == val_df['label'].values).mean()
        accuracies.append(accuracy)
        print(f"Fold {fold + 1}: {accuracy:.4f}")
    
    print(f"\nMean CV Accuracy: {np.mean(accuracies):.4f} (+/- {np.std(accuracies):.4f})")
    return accuracies


def main():
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    print("Loading data...")
    df = pd.read_csv(os.path.join(base_dir, 'data/processed/labelled_notifications.csv'))
    
    df = df.dropna(subset=['label'])
    df = df[df['label'].isin(['critical', 'important', 'not important'])]
    
    print(f"Total samples: {len(df)}")
    print(f"\nLabel distribution:\n{df['label'].value_counts()}")
    
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df['label'], random_state=42)
    print(f"\nTrain: {len(train_df)}, Test: {len(test_df)}")
    
    print("\n" + "="*50)
    print("Cross-validation results:")
    print("="*50)
    cross_validate(train_df)
    
    print("\n" + "="*50)
    print("Training final model...")
    print("="*50)
    clf = DualInputNotificationClassifier()
    clf.fit(train_df)
    
    print("\n" + "="*50)
    print("Test set evaluation:")
    print("="*50)
    clf.evaluate(test_df)
    
    analyze_app_importance(df, clf)
    
    model_path = os.path.join(base_dir, 'models/dual_classifier.joblib')
    clf.save(model_path)
    print(f"\nModel saved to {model_path}")


if __name__ == '__main__':
    main()
