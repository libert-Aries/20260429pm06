import csv
import re
from pathlib import Path
from typing import List, Tuple, Optional
from models import Word, Vocabulary


class VocabImporter:
    @staticmethod
    def import_from_file(file_path: str, encoding: str = "utf-8") -> List[Tuple[str, str, str, List[str]]]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        content = path.read_text(encoding=encoding, errors="ignore")
        
        if path.suffix == ".csv":
            return VocabImporter._parse_csv(content)
        elif path.suffix == ".txt":
            return VocabImporter._parse_text(content)
        else:
            return VocabImporter._parse_text(content)
    
    @staticmethod
    def _parse_csv(content: str) -> List[Tuple[str, str, str, List[str]]]:
        lines = content.strip().split("\n")
        words = []
        
        if not lines:
            return words
        
        first_line = lines[0].lower()
        has_header = "english" in first_line or "word" in first_line or "英文" in first_line
        
        start_index = 1 if has_header else 0
        
        for line in lines[start_index:]:
            line = line.strip()
            if not line:
                continue
            
            parts = VocabImporter._split_csv_line(line)
            
            if len(parts) >= 2:
                english = parts[0].strip()
                chinese = parts[1].strip()
                phonetic = parts[2].strip() if len(parts) > 2 else ""
                examples = [e.strip() for e in parts[3:] if e.strip()] if len(parts) > 3 else []
                
                if english and chinese:
                    words.append((english, chinese, phonetic, examples))
        
        return words
    
    @staticmethod
    def _split_csv_line(line: str) -> List[str]:
        parts = []
        current = ""
        in_quotes = False
        quote_char = None
        
        for char in line:
            if char in ('"', "'"):
                if not in_quotes:
                    in_quotes = True
                    quote_char = char
                elif char == quote_char:
                    in_quotes = False
                    quote_char = None
                else:
                    current += char
            elif char == ',' and not in_quotes:
                parts.append(current)
                current = ""
            else:
                current += char
        
        parts.append(current)
        return [p.strip('"').strip("'") for p in parts]
    
    @staticmethod
    def _parse_text(content: str) -> List[Tuple[str, str, str, List[str]]]:
        lines = content.strip().split("\n")
        words = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            result = VocabImporter._parse_line(line)
            if result:
                words.append(result)
        
        return words
    
    @staticmethod
    def _parse_line(line: str) -> Optional[Tuple[str, str, str, List[str]]]:
        parts = re.split(r'\t+| {2,}', line)
        
        if len(parts) < 2:
            match = re.match(r'^([a-zA-Z\'\-]+)\s+(.+)$', line)
            if match:
                english = match.group(1).strip()
                rest = match.group(2).strip()
                
                phonetic_match = re.search(r'(\[.+?\]|\/.+?\/)', rest)
                phonetic = ""
                chinese = rest
                
                if phonetic_match:
                    phonetic = phonetic_match.group(0)
                    chinese = rest.replace(phonetic, "").strip()
                
                return (english, chinese, phonetic, [])
            return None
        
        english = parts[0].strip()
        chinese = parts[1].strip()
        phonetic = ""
        examples = []
        
        if len(parts) > 2:
            part = parts[2].strip()
            if re.match(r'^\[.+\]$|^\/.+\/$', part):
                phonetic = part
            else:
                examples.append(part)
        
        if len(parts) > 3:
            examples.extend([p.strip() for p in parts[3:] if p.strip()])
        
        if english and chinese:
            return (english, chinese, phonetic, examples)
        
        return None
    
    @staticmethod
    def import_to_vocabulary(
        vocabulary: Vocabulary,
        file_path: str,
        encoding: str = "utf-8",
        skip_duplicates: bool = True
    ) -> Tuple[int, int]:
        word_data_list = VocabImporter.import_from_file(file_path, encoding)
        
        added_count = 0
        skipped_count = 0
        
        for english, chinese, phonetic, examples in word_data_list:
            if skip_duplicates:
                existing = vocabulary.get_word_by_english(english)
                if existing:
                    skipped_count += 1
                    continue
            
            vocabulary.add_word(english, chinese, phonetic, examples)
            added_count += 1
        
        return added_count, skipped_count
