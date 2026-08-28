import os
import json
import uuid
import logging
import math
from collections import Counter, defaultdict
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from agent_rest import ContextMirrorAgent

logger = logging.getLogger("context_agent")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.FileHandler("storage/context_agent.log", encoding="utf-8")
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

@dataclass
class EventRecord:
    id: str
    timestamp: str
    event_description: str
    interpretation: str
    emotional_shift: str
    behavioral_shift: str
    bodily_response: str
    time_to_notice: int = 0
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []

class TfidfIndex:
    """Простой TF-IDF индекс для поиска похожих событий."""
    def __init__(self):
        self.documents = []          # список текстов событий (event_description)
        self.term_doc_freq = defaultdict(int)  # частота термина в документах
        self.idf = {}
        self.tfidf_vectors = []      # векторы для каждого документа
        self.vocab = {}              # отображение термин -> индекс
        self.ready = False

    def _tokenize(self, text: str) -> List[str]:
        """Простая токенизация: нижний регистр, разделение по пробелам, удаление пунктуации."""
        import re
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)  # убираем пунктуацию
        return text.split()

    def build(self, events: List[Dict[str, Any]]):
        """Строит TF-IDF индекс на основе списка событий."""
        self.documents = []
        self.term_doc_freq.clear()
        self.idf.clear()
        self.tfidf_vectors = []
        self.vocab.clear()

        # Шаг 1: собираем термины и частоты по документам
        for event in events:
            text = event.get("event_description", "")
            if not text:
                continue
            tokens = self._tokenize(text)
            self.documents.append(text)
            # подсчитываем уникальные термины в документе для частоты по документам (DF)
            unique_terms = set(tokens)
            for term in unique_terms:
                self.term_doc_freq[term] += 1

        if not self.documents:
            self.ready = False
            return

        # Шаг 2: строим словарь (vocab) и IDF
        all_terms = set(self.term_doc_freq.keys())
        self.vocab = {term: idx for idx, term in enumerate(all_terms)}
        N = len(self.documents)
        for term, df in self.term_doc_freq.items():
            # idf = log((N + 1) / (df + 1)) + 1 (smooth)
            self.idf[term] = math.log((N + 1) / (df + 1)) + 1

        # Шаг 3: строим TF-IDF векторы для каждого документа
        for event in events:
            text = event.get("event_description", "")
            if not text:
                self.tfidf_vectors.append({})  # пустой вектор
                continue
            tokens = self._tokenize(text)
            tf = Counter(tokens)
            vec = {}
            for term, count in tf.items():
                if term in self.vocab:
                    vec[term] = count * self.idf.get(term, 1.0)
            self.tfidf_vectors.append(vec)

        self.ready = True
        logger.info(f"TF-IDF индекс построен: {len(self.documents)} документов, {len(self.vocab)} уникальных терминов.")

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Вычисляет косинусное сходство между двумя разреженными векторами."""
        dot = 0.0
        norm1 = 0.0
        norm2 = 0.0
        # более эффективно через пересечение ключей
        for term in set(vec1.keys()) & set(vec2.keys()):
            dot += vec1[term] * vec2[term]
        for val in vec1.values():
            norm1 += val * val
        for val in vec2.values():
            norm2 += val * val
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (math.sqrt(norm1) * math.sqrt(norm2))

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Возвращает индексы top_k наиболее похожих документов с оценкой сходства."""
        if not self.ready or not self.documents:
            return []
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []
        # строим вектор запроса
        q_vec = {}
        for term in query_tokens:
            if term in self.vocab:
                # TF запроса = 1 (бинарный), умножаем на IDF
                q_vec[term] = 1.0 * self.idf.get(term, 1.0)
        if not q_vec:
            return []
        # вычисляем сходство с каждым документом
        similarities = []
        for idx, doc_vec in enumerate(self.tfidf_vectors):
            if doc_vec:
                sim = self._cosine_similarity(q_vec, doc_vec)
                if sim > 0:
                    similarities.append((idx, sim))
        # сортируем по убыванию сходства
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]

class ContextStore:
    def __init__(self, storage_path: str = "my_context_mirror.json"):
        self.storage_path = storage_path
        self.events = []
        self.index = TfidfIndex()
        self.index_dirty = False
        self._load()

    def add_event(self, event: Dict[str, Any]):
        self.events.append(event)
        self.index_dirty = True
        self._save()

    def _save(self):
        data = {
            "version": "2.0",
            "events": self.events
        }
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "events" in data:
                        self.events = data.get("events", [])
                    else:
                        self.events = data
                logger.info(f"Загружено {len(self.events)} событий из {self.storage_path}")
            except Exception as e:
                logger.error(f"Ошибка загрузки: {e}")
                self.events = []
        else:
            self.events = []
        # после загрузки индекс грязный, перестроим при первом запросе
        self.index_dirty = True

    def rebuild_index(self):
        """Перестраивает TF-IDF индекс, если он грязный."""
        if self.index_dirty:
            logger.info("Перестроение TF-IDF индекса...")
            self.index.build(self.events)
            self.index_dirty = False
            logger.info("Индекс перестроен.")
        else:
            logger.debug("Индекс уже актуален, перестроение не требуется.")

    def find_similar_events(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Возвращает события, наиболее похожие на запрос, используя TF-IDF."""
        self.rebuild_index()
        if not self.index.ready or not self.events:
            return []
        results = self.index.search(query, top_k)
        # возвращаем сами события
        return [self.events[idx] for idx, _ in results]

class RetrospectiveSession:
    def __init__(self, store: ContextStore, agent: ContextMirrorAgent):
        self.store = store
        self.agent = agent

    def run(self, user_stream: str) -> Dict[str, Any]:
        analysis = self.agent.analyze_stream(user_stream)
        saved_events = []
        now = datetime.now().isoformat()

        for ed in analysis.get("events_detected", []):
            event_data = {
                "id": str(uuid.uuid4()),
                "timestamp": now,
                "event_description": ed.get("event_description", ""),
                "interpretation": ed.get("interpretation", ""),
                "emotional_shift": ed.get("emotional_shift", ""),
                "behavioral_shift": ed.get("behavioral_shift", ""),
                "bodily_response": ed.get("bodily_response", ""),
                "tags": ed.get("tags", [])
            }
            self.store.add_event(event_data)
            saved_events.append(event_data)

        report = self.agent.generate_report(saved_events)
        return {
            "questions": analysis.get("questions_for_reflection", []),
            "report": report
        }
