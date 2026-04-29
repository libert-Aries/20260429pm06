from datetime import datetime, timedelta
from typing import Tuple
from models import WordProgress, WordStatus


class ReviewRating:
    AGAIN = 1
    HARD = 2
    GOOD = 3
    EASY = 4
    
    @classmethod
    def is_valid(cls, rating: int) -> bool:
        return cls.AGAIN <= rating <= cls.EASY


class MemoryCurve:
    MIN_EASE_FACTOR = 1.3
    INITIAL_INTERVAL = 1
    SECOND_INTERVAL = 6
    
    @staticmethod
    def calculate_interval(
        current_interval: int,
        ease_factor: float,
        rating: int,
        review_count: int
    ) -> Tuple[int, float]:
        new_ease = ease_factor
        new_interval = current_interval
        
        if rating == ReviewRating.AGAIN:
            new_ease = max(ease_factor - 0.2, MemoryCurve.MIN_EASE_FACTOR)
            new_interval = 1
            
        elif rating == ReviewRating.HARD:
            new_ease = max(ease_factor - 0.15, MemoryCurve.MIN_EASE_FACTOR)
            if review_count == 0:
                new_interval = 1
            elif review_count == 1:
                new_interval = 3
            else:
                new_interval = int(current_interval * new_ease * 0.8)
                
        elif rating == ReviewRating.GOOD:
            if review_count == 0:
                new_interval = MemoryCurve.INITIAL_INTERVAL
            elif review_count == 1:
                new_interval = MemoryCurve.SECOND_INTERVAL
            else:
                new_interval = int(current_interval * ease_factor)
                
        elif rating == ReviewRating.EASY:
            new_ease = ease_factor + 0.15
            if review_count == 0:
                new_interval = MemoryCurve.INITIAL_INTERVAL
            elif review_count == 1:
                new_interval = int(MemoryCurve.SECOND_INTERVAL * ease_factor)
            else:
                new_interval = int(current_interval * ease_factor * 1.3)
        
        new_interval = max(new_interval, 1)
        return new_interval, new_ease
    
    @staticmethod
    def update_progress(
        progress: WordProgress,
        rating: int,
        now: datetime = None
    ) -> WordProgress:
        if now is None:
            now = datetime.now()
            
        if not ReviewRating.is_valid(rating):
            raise ValueError(f"Invalid rating: {rating}. Must be 1-4.")
        
        current_review_count = progress.review_count
        
        new_interval, new_ease = MemoryCurve.calculate_interval(
            current_interval=progress.interval,
            ease_factor=progress.ease_factor,
            rating=rating,
            review_count=current_review_count
        )
        
        progress.review_count += 1
        progress.last_review_time = now
        
        if rating >= ReviewRating.GOOD:
            progress.correct_count += 1
        
        progress.interval = new_interval
        progress.ease_factor = new_ease
        progress.next_review_time = now + timedelta(days=new_interval)
        
        if rating == ReviewRating.AGAIN:
            progress.status = WordStatus.LEARNING
        elif rating >= ReviewRating.GOOD and progress.review_count >= 5:
            progress.status = WordStatus.MASTERED
        else:
            progress.status = WordStatus.LEARNING
        
        return progress
    
    @staticmethod
    def get_review_priority(progress: WordProgress, now: datetime = None) -> float:
        if now is None:
            now = datetime.now()
            
        if progress.next_review_time is None:
            return 0.0
            
        days_late = (now - progress.next_review_time).total_seconds() / (24 * 3600)
        days_late = max(days_late, 0)
        
        priority = days_late * (1.0 / max(progress.ease_factor, 1.3))
        
        return priority
