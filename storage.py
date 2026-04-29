import json
import os
from pathlib import Path
from typing import Optional

from models import Vocabulary, WordProgress, DailyRecord
from word_manager import WordManager


class Storage:
    DEFAULT_DATA_DIR = "./vocab_data"
    VOCAB_FILE = "vocabulary.json"
    PROGRESS_FILE = "progress.json"
    RECORDS_FILE = "daily_records.json"
    CONFIG_FILE = "config.json"
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir) if data_dir else Path(self.DEFAULT_DATA_DIR)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def save_manager(self, manager: WordManager):
        self.save_vocabulary(manager.vocabulary)
        self.save_progress(manager.progress_data)
        self.save_daily_records(manager.daily_records)
        self.save_config(manager.config)
    
    def load_manager(self, manager: Optional[WordManager] = None) -> WordManager:
        if manager is None:
            manager = WordManager()
        
        vocabulary = self.load_vocabulary()
        if vocabulary:
            manager.vocabulary = vocabulary
        
        progress_data = self.load_progress()
        if progress_data:
            manager.progress_data = progress_data
        
        daily_records = self.load_daily_records()
        if daily_records:
            manager.daily_records = daily_records
        
        config = self.load_config()
        if config:
            manager.config = config
        
        return manager
    
    def save_vocabulary(self, vocabulary: Vocabulary):
        file_path = self.data_dir / self.VOCAB_FILE
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(vocabulary.to_dict(), f, ensure_ascii=False, indent=2)
    
    def load_vocabulary(self) -> Optional[Vocabulary]:
        file_path = self.data_dir / self.VOCAB_FILE
        if not file_path.exists():
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return Vocabulary.from_dict(data)
    
    def save_progress(self, progress_data: dict):
        file_path = self.data_dir / self.PROGRESS_FILE
        data = {
            str(word_id): progress.to_dict()
            for word_id, progress in progress_data.items()
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_progress(self) -> Optional[dict]:
        file_path = self.data_dir / self.PROGRESS_FILE
        if not file_path.exists():
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        progress_data = {}
        for word_id_str, progress_dict in data.items():
            word_id = int(word_id_str)
            progress_data[word_id] = WordProgress.from_dict(progress_dict)
        
        return progress_data
    
    def save_daily_records(self, daily_records: dict):
        file_path = self.data_dir / self.RECORDS_FILE
        data = {
            date_key: record.to_dict()
            for date_key, record in daily_records.items()
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_daily_records(self) -> Optional[dict]:
        file_path = self.data_dir / self.RECORDS_FILE
        if not file_path.exists():
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        daily_records = {}
        for date_key, record_dict in data.items():
            daily_records[date_key] = DailyRecord.from_dict(record_dict)
        
        return daily_records
    
    def save_config(self, config: dict):
        file_path = self.data_dir / self.CONFIG_FILE
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def load_config(self) -> Optional[dict]:
        file_path = self.data_dir / self.CONFIG_FILE
        if not file_path.exists():
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
