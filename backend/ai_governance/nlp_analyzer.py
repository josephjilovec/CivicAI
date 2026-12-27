"""
NLP Analyzer for pattern detection and text analysis
"""
from typing import List, Dict, Optional
import logging
from config import settings
import numpy as np
from collections import Counter
import re

logger = logging.getLogger(__name__)


class NLPAnalyzer:
    """
    NLP analyzer for detecting patterns in text:
    - Repeated wording
    - Inconsistent narratives
    - Common misconduct patterns
    - Entity extraction
    """
    
    def __init__(self):
        self.model = None

    
    def _load_model(self):
        """Load NLP model"""
        try:
            # Use lightweight model for embeddings
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL, local_files_only=True)
            logger.info("NLP model loaded")
        except Exception as e:
            logger.error(f"Error loading NLP model: {e}")
            self.model = None
    
    async def detect_patterns(self, text: str) -> List[Dict]:
        """Detect patterns in text"""
        patterns = []
        
        # Detect repeated phrases
        repeated = self._detect_repeated_phrases(text)
        if repeated:
            patterns.append({
                "pattern_type": "repeated_phrases",
                "description": f"Found {len(repeated)} repeated phrases",
                "confidence": 0.7,
                "evidence": repeated
            })
        
        # Detect inconsistent language
        inconsistencies = self._detect_inconsistencies(text)
        if inconsistencies:
            patterns.append({
                "pattern_type": "inconsistent_narrative",
                "description": "Detected inconsistent language patterns",
                "confidence": 0.6,
                "evidence": inconsistencies
            })
        
        return patterns
    
    async def analyze(self, text: str) -> Dict:
        """Comprehensive NLP analysis"""
        return {
            "entities": await self.extract_entities(text),
            "sentiment": self._analyze_sentiment(text),
            "key_phrases": self._extract_key_phrases(text),
            "patterns": await self.detect_patterns(text)
        }
    
    async def extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities (people, organizations, locations)"""
        entities = []
        
        # Simple regex-based extraction (in production, use spaCy or similar)
        # Names (capitalized words, 2+ words)
        name_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b'
        names = re.findall(name_pattern, text)
        
        for name in set(names):
            entities.append({
                "text": name,
                "type": "PERSON",
                "confidence": 0.6
            })
        
        # Organizations (common patterns)
        org_patterns = [
            r'\b[A-Z][a-z]+\s+(?:Department|Agency|Bureau|Office)\b',
            r'\bFBI|DOJ|DEA|ATF\b'
        ]
        
        for pattern in org_patterns:
            orgs = re.findall(pattern, text)
            for org in set(orgs):
                entities.append({
                    "text": org,
                    "type": "ORG",
                    "confidence": 0.8
                })
        
        return entities
    
    def _detect_repeated_phrases(self, text: str, min_length: int = 3) -> List[str]:
        """Detect repeated phrases in text"""
        words = text.lower().split()
        phrases = []
        
        # Extract n-grams
        for n in range(min_length, min(6, len(words))):
            for i in range(len(words) - n + 1):
                phrase = ' '.join(words[i:i+n])
                phrases.append(phrase)
        
        # Count occurrences
        phrase_counts = Counter(phrases)
        
        # Return phrases that appear multiple times
        repeated = [phrase for phrase, count in phrase_counts.items() if count > 2]
        return repeated[:10]  # Top 10
    
    def _detect_inconsistencies(self, text: str) -> List[str]:
        """Detect inconsistent language patterns"""
        inconsistencies = []
        
        # Check for contradictory statements (simple heuristic)
        contradiction_patterns = [
            (r'\b(?:no|never|not|none)\b.*\b(?:yes|always|all|every)\b', 'contradiction'),
            (r'\b(?:denied|refused)\b.*\b(?:admitted|confirmed)\b', 'contradiction'),
        ]
        
        for pattern, type in contradiction_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                inconsistencies.append(f"{type}: {len(matches)} instances")
        
        return inconsistencies
    
    def _analyze_sentiment(self, text: str) -> Dict:
        """Simple sentiment analysis"""
        # Simple keyword-based sentiment (in production, use proper model)
        positive_words = ['good', 'excellent', 'proper', 'correct', 'appropriate']
        negative_words = ['bad', 'wrong', 'inappropriate', 'violation', 'misconduct']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
        elif negative_count > positive_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "positive_score": positive_count,
            "negative_score": negative_count
        }
    
    def _extract_key_phrases(self, text: str, top_n: int = 10) -> List[str]:
        """Extract key phrases from text"""
        # Simple frequency-based extraction
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        word_counts = Counter(words)
        
        # Filter common stop words
        stop_words = {'that', 'this', 'with', 'from', 'have', 'were', 'been', 'their', 'there'}
        filtered = {word: count for word, count in word_counts.items() if word not in stop_words}
        
        top_phrases = [word for word, _ in Counter(filtered).most_common(top_n)]
        return top_phrases
    
    async def compare_documents(self, doc1: str, doc2: str) -> Dict:
        """Compare two documents for similarity and inconsistencies"""
        if not settings.ENABLE_EMBEDDINGS:
            from sklearn.feature_extraction.text import TfidfVectorizer
            try:
                matrix = TfidfVectorizer().fit_transform([doc1, doc2])
                similarity = float((matrix[0] @ matrix[1].T).toarray()[0, 0])
            except ValueError:
                similarity = 0.0
            return {"similarity": similarity, "similarity_percent": similarity * 100, "method": "tfidf"}
        if self.model is None:
            self._load_model()
        if self.model is None:
            return {"error": "Optional embedding model not available locally"}
        
        # Generate embeddings
        embeddings = self.model.encode([doc1, doc2])
        
        # Calculate similarity
        similarity = np.dot(embeddings[0], embeddings[1]) / (
            np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
        )
        
        return {
            "similarity": float(similarity),
            "similarity_percent": float(similarity * 100)
        }

