import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, date
from typing import List, Dict, Optional
from enum import Enum


class WordStatus(Enum):
    NEW = "new"
    LEARNING = "learning"
    MASTERED = "mastered"
    IGNORED = "ignored"


@dataclass
class Word:
    id: int
    english: str
    chinese: str
    phonetic: str = ""
    examples: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Word":
        return cls(**data)


@dataclass
class WordProgress:
    word_id: int
    status: WordStatus = WordStatus.NEW
    review_count: int = 0
    correct_count: int = 0
    last_review_time: Optional[datetime] = None
    next_review_time: Optional[datetime] = None
    ease_factor: float = 2.5
    interval: int = 1
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data["status"] = self.status.value
        if self.last_review_time:
            data["last_review_time"] = self.last_review_time.isoformat()
        if self.next_review_time:
            data["next_review_time"] = self.next_review_time.isoformat()
        data["created_at"] = self.created_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> "WordProgress":
        data = data.copy()
        data["status"] = WordStatus(data.get("status", "new"))
        if data.get("last_review_time"):
            data["last_review_time"] = datetime.fromisoformat(data["last_review_time"])
        if data.get("next_review_time"):
            data["next_review_time"] = datetime.fromisoformat(data["next_review_time"])
        if data.get("created_at"):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        return cls(**data)
    
    def is_due_today(self) -> bool:
        if not self.next_review_time:
            return False
        return self.next_review_time.date() <= date.today()
    
    def is_learning(self) -> bool:
        return self.status in [WordStatus.NEW, WordStatus.LEARNING]


@dataclass
class DailyRecord:
    date: date
    new_words_learned: int = 0
    words_reviewed: int = 0
    correct_reviews: int = 0
    total_review_time_seconds: int = 0
    is_checked_in: bool = False
    
    def to_dict(self) -> Dict:
        return {
            "date": self.date.isoformat(),
            "new_words_learned": self.new_words_learned,
            "words_reviewed": self.words_reviewed,
            "correct_reviews": self.correct_reviews,
            "total_review_time_seconds": self.total_review_time_seconds,
            "is_checked_in": self.is_checked_in
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "DailyRecord":
        return cls(
            date=date.fromisoformat(data["date"]),
            new_words_learned=data.get("new_words_learned", 0),
            words_reviewed=data.get("words_reviewed", 0),
            correct_reviews=data.get("correct_reviews", 0),
            total_review_time_seconds=data.get("total_review_time_seconds", 0),
            is_checked_in=data.get("is_checked_in", False)
        )


@dataclass
class Vocabulary:
    words: Dict[int, Word] = field(default_factory=dict)
    next_word_id: int = 1
    
    def add_word(self, english: str, chinese: str, phonetic: str = "", 
                 examples: List[str] = None) -> Word:
        word = Word(
            id=self.next_word_id,
            english=english,
            chinese=chinese,
            phonetic=phonetic,
            examples=examples or []
        )
        self.words[word.id] = word
        self.next_word_id += 1
        return word
    
    def get_word(self, word_id: int) -> Optional[Word]:
        return self.words.get(word_id)
    
    def get_word_by_english(self, english: str) -> Optional[Word]:
        for word in self.words.values():
            if word.english.lower() == english.lower():
                return word
        return None
    
    def to_dict(self) -> Dict:
        return {
            "words": {str(k): v.to_dict() for k, v in self.words.items()},
            "next_word_id": self.next_word_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Vocabulary":
        vocab = cls()
        vocab.next_word_id = data.get("next_word_id", 1)
        words_data = data.get("words", {})
        for word_id_str, word_data in words_data.items():
            word = Word.from_dict(word_data)
            vocab.words[word.id] = word
        return vocab
    
    def get_all_words(self) -> List[Word]:
        return list(self.words.values())
