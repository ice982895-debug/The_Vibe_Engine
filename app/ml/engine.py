# app/ml/engine.py
from transformers import pipeline
import re
from collections import Counter

class VibeEngine:
    """
    The 'Vibe Engine' adapted from the Data Science notebook.
    """
    def __init__(self):
        print("Initializing Vibe Engine (Hugging Face Pipeline)...")
        # Uses the default model from your notebook
        self.classifier = pipeline("sentiment-analysis")

    def extract_keywords(self, text: str):
        """
        Simple extraction of significant words (adjectives/nouns) 
        to fulfill the 'Advanced Twist' requirement.
        """
        # Basic stop words to ignore
        stopwords = {'the', 'and', 'is', 'was', 'to', 'of', 'in', 'it', 'for', 'my', 'had', 'very', 'but', 'so'}
        
        # Clean and tokenize
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter stopwords and short words
        meaningful_words = [w for w in words if w not in stopwords and len(w) > 3]
        
        # Return most common words as "keywords"
        most_common = Counter(meaningful_words).most_common(3)
        return [word[0] for word in most_common]

    def analyze(self, text: str):
        """
        Converts raw text into the Project Brief's JSON format.
        """
        # 1. Get raw sentiment from model
        result = self.classifier(text)[0]
        label = result['label']
        confidence = result['score']

        # 2. Calculate 'Vibe Score' (0-100)
        # If POSITIVE: Score between 50 and 100 based on confidence
        # If NEGATIVE: Score between 0 and 50 based on confidence (inverted)
        if label == 'POSITIVE':
            vibe_score = 50 + (confidence * 50)
        else:
            vibe_score = 50 - (confidence * 50)
            
        # Normalize to integer 0-100
        vibe_score = int(max(0, min(100, vibe_score)))

        # 3. Extract Keywords
        keywords = self.extract_keywords(text)

        return {
            "vibe_score": vibe_score,
            "sentiment": label,
            "keywords": keywords
        }

# Global instance
vibe_engine = VibeEngine()