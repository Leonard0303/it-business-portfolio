import re
from collections import Counter, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Deque, Dict, Iterable, List, Optional, Tuple

import spacy
from transformers import pipeline

_PRONOUNS = {
    "it",
    "this",
    "that",
    "these",
    "those",
    "he",
    "she",
    "they",
    "them",
    "him",
    "her",
    "its",
    "their",
    "there",
    "here",
}


# Загружаем spaCy модель
nlp = spacy.load("en_core_web_sm")

# Модель анализа эмоций
emotion_analyzer = pipeline("sentiment-analysis")


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def _extract_entities(doc) -> List[Tuple[str, str]]:
    return [(ent.text, ent.label_) for ent in doc.ents]


def _extract_keywords(doc, limit: int = 10) -> List[str]:
    keywords = [token.lemma_.lower() for token in doc if token.is_alpha and not token.is_stop]
    return keywords[:limit]


def _detect_intent(text: str, doc) -> str:
    t = text.lower().strip()
    if not t:
        return "empty"
    if t in {"hi", "hello", "hey", "good morning", "good evening"}:
        return "greeting"
    if any(x in t for x in ["thank", "thanks", "thx"]):
        return "gratitude"
    if any(x in t for x in ["bye", "goodbye", "see you"]):
        return "goodbye"
    if "?" in t:
        return "question"
    if any(token.pos_ == "VERB" for token in doc) and any(x in t for x in ["help", "explain", "tell me", "what is", "how to"]):
        return "request_help"
    return "statement"


def _is_pronoun_heavy(doc) -> bool:
    tokens = [t.text.lower() for t in doc if t.is_alpha]
    if not tokens:
        return False
    pron_count = sum(1 for t in tokens if t in _PRONOUNS)
    return (pron_count / max(len(tokens), 1)) >= 0.25


def _flatten_history_text(history: Iterable[Dict[str, Any]], max_items: int = 8) -> str:
    items = []
    for m in list(history)[-max_items:]:
        c = m.get("content") if isinstance(m, dict) else None
        if isinstance(c, str) and c.strip():
            items.append(c.strip())
    return "\n".join(items)


def _collect_recent_entities(history: Iterable[Dict[str, Any]], max_items: int = 12) -> List[Tuple[str, str]]:
    collected: List[Tuple[str, str]] = []
    for m in list(history)[-max_items:]:
        c = m.get("content") if isinstance(m, dict) else None
        if not isinstance(c, str) or not c.strip():
            continue
        doc = nlp(c)
        ents = _extract_entities(doc)
        for ent in ents:
            collected.append(ent)
    return collected


def _resolve_pronoun_subject(doc, recent_entities: List[Tuple[str, str]]) -> Optional[str]:
    if not recent_entities:
        return None
    has_pron = any(t.text.lower() in _PRONOUNS for t in doc if t.is_alpha)
    if not has_pron:
        return None
    for ent_text, ent_label in reversed(recent_entities):
        if ent_label in {"PERSON", "ORG", "GPE", "PRODUCT", "EVENT", "WORK_OF_ART", "LAW", "NORP"}:
            return ent_text
    return recent_entities[-1][0]


def _emotion_trend(history: Iterable[Dict[str, Any]], max_items: int = 6) -> Dict[str, Any]:
    items = [m for m in list(history)[-max_items:] if isinstance(m, dict) and isinstance(m.get("content"), str)]
    if not items:
        return {"trend": "unknown", "labels": []}

    labels: List[str] = []
    for m in items:
        try:
            labels.append(emotion_analyzer(m["content"])[0]["label"])
        except Exception:
            continue

    if not labels:
        return {"trend": "unknown", "labels": []}

    most_recent = labels[-1]
    majority = Counter(labels).most_common(1)[0][0]
    trend = "stable" if most_recent == majority else "shifting"
    return {"trend": trend, "labels": labels}


def _context_topic_keywords(history: Iterable[Dict[str, Any]], limit: int = 12) -> List[str]:
    text = _flatten_history_text(history, max_items=10)
    if not text:
        return []
    doc = nlp(text)
    kws = [t.lemma_.lower() for t in doc if t.is_alpha and not t.is_stop]
    most = [w for w, _ in Counter(kws).most_common(limit)]
    return most


@dataclass
class LocalDialogueMemory:
    """Локальная (in-process) память на чат.

    Этот класс не зависит от Telegram и может использоваться в любом месте,
    если захочешь перейти от memory.json к памяти по chat_id.
    """

    max_turns: int = 20
    ttl_seconds: int = 60 * 60 * 6
    _store: Dict[str, Deque[Dict[str, Any]]] = None
    _last_seen: Dict[str, datetime] = None

    def __post_init__(self):
        self._store = {} if self._store is None else self._store
        self._last_seen = {} if self._last_seen is None else self._last_seen

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

    def _gc(self):
        now = self._now()
        to_delete = []
        for key, ts in self._last_seen.items():
            if (now - ts).total_seconds() > self.ttl_seconds:
                to_delete.append(key)
        for key in to_delete:
            self._store.pop(key, None)
            self._last_seen.pop(key, None)

    def append(self, dialogue_id: str, role: str, content: str):
        self._gc()
        dialogue_id = str(dialogue_id)
        if dialogue_id not in self._store:
            self._store[dialogue_id] = deque(maxlen=self.max_turns)
        self._store[dialogue_id].append({"role": role, "content": _normalize_text(content)})
        self._last_seen[dialogue_id] = self._now()

    def get(self, dialogue_id: str) -> List[Dict[str, Any]]:
        self._gc()
        return list(self._store.get(str(dialogue_id), []))

def analyze_text(text: str, history: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """
    Анализирует текст и возвращает:
    - keywords (ключевые слова)
    - entities (именованные сущности)
    - emotion (эмоциональный тон)

    Если передан history (список сообщений вида {role, content}),
    дополнительно вернёт контекст:
    - intent (примерный интент текущей реплики)
    - context_keywords / context_entities (по последним сообщениям)
    - resolved_subject (попытка понять "это/он/она" на основе прошлых сущностей)
    - emotion_trend (стабильно/меняется)
    """
    text = _normalize_text(text)
    doc = nlp(text)

    entities = _extract_entities(doc)
    keywords = _extract_keywords(doc, limit=10)

    try:
        emotion = emotion_analyzer(text)[0]
    except Exception:
        emotion = {"label": "UNKNOWN", "score": 0.0}

    result: Dict[str, Any] = {
        "keywords": keywords,
        "entities": entities,
        "emotion": emotion,
    }

    intent = _detect_intent(text, doc)
    result["intent"] = intent

    if history:
        recent_entities = _collect_recent_entities(history, max_items=12)
        ctx_keywords = _context_topic_keywords(history, limit=12)
        resolved_subject = _resolve_pronoun_subject(doc, recent_entities)

        result["context"] = {
            "context_keywords": ctx_keywords,
            "context_entities": recent_entities[-20:],
            "resolved_subject": resolved_subject,
            "pronoun_heavy": _is_pronoun_heavy(doc),
            "emotion_trend": _emotion_trend(history, max_items=6),
        }

    return result
