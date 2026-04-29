import random
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

from models import Word, WordProgress, WordStatus, Vocabulary, DailyRecord
from memory_curve import MemoryCurve, ReviewRating


class WordManager:
    def __init__(self):
        self.vocabulary = Vocabulary()
        self.progress_data: Dict[int, WordProgress] = {}
        self.daily_records: Dict[str, DailyRecord] = {}
        self.config = {
            "daily_new_word_limit": 20,
            "review_before_new": True,
            "min_review_interval_hours": 4
        }
    
    def _get_or_create_progress(self, word_id: int) -> WordProgress:
        if word_id not in self.progress_data:
            self.progress_data[word_id] = WordProgress(word_id=word_id)
        return self.progress_data[word_id]
    
    def _get_today_record(self) -> DailyRecord:
        today_key = date.today().isoformat()
        if today_key not in self.daily_records:
            self.daily_records[today_key] = DailyRecord(date=date.today())
        return self.daily_records[today_key]
    
    def get_due_words(self, for_date: date = None) -> List[Tuple[Word, WordProgress]]:
        if for_date is None:
            for_date = date.today()
        
        due_list = []
        now = datetime.now()
        
        for word_id, progress in self.progress_data.items():
            if progress.status == WordStatus.IGNORED:
                continue
            
            if progress.next_review_time is None:
                continue
            
            if progress.next_review_time.date() <= for_date:
                word = self.vocabulary.get_word(word_id)
                if word:
                    due_list.append((word, progress))
        
        due_list.sort(
            key=lambda x: MemoryCurve.get_review_priority(x[1], now),
            reverse=True
        )
        
        return due_list
    
    def get_available_new_words(self) -> List[Word]:
        new_words = []
        for word in self.vocabulary.get_all_words():
            progress = self.progress_data.get(word.id)
            if progress is None or progress.status == WordStatus.NEW:
                new_words.append(word)
        
        random.shuffle(new_words)
        return new_words
    
    def get_today_new_words_remaining(self) -> int:
        today_record = self._get_today_record()
        limit = self.config["daily_new_word_limit"]
        remaining = limit - today_record.new_words_learned
        return max(remaining, 0)
    
    def get_today_learning_plan(self) -> Tuple[List[Tuple[Word, WordProgress]], List[Word]]:
        due_words = self.get_due_words()
        
        new_words_available = self.get_available_new_words()
        new_remaining = self.get_today_new_words_remaining()
        
        new_words_today = new_words_available[:new_remaining]
        
        return due_words, new_words_today
    
    def start_learning_new_word(self, word: Word) -> WordProgress:
        progress = self._get_or_create_progress(word.id)
        return progress
    
    def submit_review(
        self,
        word: Word,
        progress: WordProgress,
        rating: int,
        is_new_word: bool = False
    ) -> WordProgress:
        MemoryCurve.update_progress(progress, rating)
        
        today_record = self._get_today_record()
        today_record.words_reviewed += 1
        
        if rating >= ReviewRating.GOOD:
            today_record.correct_reviews += 1
        
        if is_new_word:
            today_record.new_words_learned += 1
        
        return progress
    
    def set_word_ignored(self, word_id: int, ignored: bool = True):
        progress = self._get_or_create_progress(word_id)
        progress.status = WordStatus.IGNORED if ignored else WordStatus.LEARNING
    
    def get_statistics(self) -> Dict:
        total_words = len(self.vocabulary.words)
        
        status_counts = defaultdict(int)
        for progress in self.progress_data.values():
            status_counts[progress.status.value] += 1
        
        new_words_count = 0
        for word_id in self.vocabulary.words:
            if word_id not in self.progress_data:
                new_words_count += 1
        status_counts["new"] += new_words_count
        
        due_words = self.get_due_words()
        
        today_record = self._get_today_record()
        
        total_reviewed = sum(
            1 for p in self.progress_data.values()
            if p.review_count > 0
        )
        
        total_mastered = status_counts.get("mastered", 0)
        
        streak_days = self._calculate_streak()
        
        return {
            "total_words": total_words,
            "new_words": status_counts.get("new", 0),
            "learning_words": status_counts.get("learning", 0),
            "mastered_words": total_mastered,
            "ignored_words": status_counts.get("ignored", 0),
            "due_words_today": len(due_words),
            "today_new_learned": today_record.new_words_learned,
            "today_reviewed": today_record.words_reviewed,
            "today_correct_rate": (
                today_record.correct_reviews / today_record.words_reviewed
                if today_record.words_reviewed > 0 else 0
            ),
            "total_reviewed_words": total_reviewed,
            "streak_days": streak_days,
            "daily_new_limit": self.config["daily_new_word_limit"]
        }
    
    def _calculate_streak(self) -> int:
        if not self.daily_records:
            return 0
        
        today = date.today()
        streak = 0
        check_date = today
        
        sorted_dates = sorted(self.daily_records.keys(), reverse=True)
        
        for date_str in sorted_dates:
            record = self.daily_records[date_str]
            record_date = date.fromisoformat(date_str)
            
            days_diff = (check_date - record_date).days
            
            if days_diff == 0 or days_diff == 1:
                if record.is_checked_in or record.words_reviewed > 0 or record.new_words_learned > 0:
                    streak += 1
                    check_date = record_date
                else:
                    break
            else:
                break
        
        return streak
    
    def check_in_today(self):
        today_record = self._get_today_record()
        today_record.is_checked_in = True
    
    def update_config(self, key: str, value):
        if key in self.config:
            self.config[key] = value
    
    def get_config(self) -> Dict:
        return self.config.copy()
