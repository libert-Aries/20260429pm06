import sys
import os
from datetime import date
from pathlib import Path

from models import Word, WordProgress
from word_manager import WordManager
from vocab_importer import VocabImporter
from storage import Storage
from memory_curve import ReviewRating


class VocabApp:
    def __init__(self):
        self.manager = WordManager()
        self.storage = Storage()
        self.manager = self.storage.load_manager(self.manager)
    
    def save_data(self):
        self.storage.save_manager(self.manager)
        print("\n✓ 数据已保存")
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self, title: str):
        print("=" * 50)
        print(f"  {title}")
        print("=" * 50)
        print()
    
    def show_menu(self):
        self.clear_screen()
        self.print_header("单词记忆背词工具")
        
        stats = self.manager.get_statistics()
        
        print(f"📅 今日日期: {date.today().strftime('%Y-%m-%d')}")
        print(f"🔥 连续打卡: {stats['streak_days']} 天")
        print()
        print("【今日学习进度】")
        print(f"  📖 待复习单词: {stats['due_words_today']} 个")
        print(f"  🆕 今日可学新词: {self.manager.get_today_new_words_remaining()} 个 (上限: {stats['daily_new_limit']})")
        print(f"  ✅ 今日已复习: {stats['today_reviewed']} 个")
        print(f"  🆕 今日已学新词: {stats['today_new_learned']} 个")
        if stats['today_reviewed'] > 0:
            print(f"  📊 今日正确率: {stats['today_correct_rate']:.0%}")
        print()
        print("【总体统计】")
        print(f"  📚 总词库: {stats['total_words']} 个")
        print(f"  🆕 未学习: {stats['new_words']} 个")
        print(f"  📖 学习中: {stats['learning_words']} 个")
        print(f"  ✅ 已掌握: {stats['mastered_words']} 个")
        print()
        
        print("请选择功能:")
        print("  1. 开始今日学习（复习优先）")
        print("  2. 仅复习旧词")
        print("  3. 学习新单词")
        print("  4. 导入词库")
        print("  5. 设置每日新词上限")
        print("  6. 查看详细统计")
        print("  7. 打卡并退出")
        print("  0. 退出（不打卡）")
        print()
        
        choice = input("请输入选项 (0-7): ").strip()
        return choice
    
    def display_word(self, word: Word, progress: WordProgress = None, show_answer: bool = False):
        print(f"\n{'='*40}")
        print(f"【单词】{word.english}")
        if word.phonetic:
            print(f"【音标】{word.phonetic}")
        
        if show_answer:
            print(f"【释义】{word.chinese}")
            if word.examples:
                print("【例句】")
                for i, example in enumerate(word.examples[:3], 1):
                    print(f"  {i}. {example}")
        
        if progress and progress.review_count > 0:
            print()
            print(f"📊 复习次数: {progress.review_count} 次")
            print(f"✅ 正确次数: {progress.correct_count} 次")
            if progress.next_review_time:
                print(f"⏰ 下次复习: {progress.next_review_time.strftime('%Y-%m-%d')}")
        
        print('='*40)
    
    def get_rating_from_user(self) -> int:
        print("\n请选择你的熟悉程度:")
        print("  1. 陌生 (Again) - 完全不记得，明天再复习")
        print("  2. 困难 (Hard) - 有点印象，但不确定")
        print("  3. 良好 (Good) - 记得，需要再巩固")
        print("  4. 简单 (Easy) - 非常熟悉，可以延长复习间隔")
        print("  s. 跳过这个单词")
        print("  q. 退出当前学习")
        
        while True:
            choice = input("\n请输入选项 (1-4/s/q): ").strip().lower()
            
            if choice == 'q':
                return -1
            elif choice == 's':
                return 0
            elif choice in ['1', '2', '3', '4']:
                return int(choice)
            else:
                print("无效输入，请重新选择")
    
    def review_word(self, word: Word, progress: WordProgress, is_new: bool = False) -> bool:
        self.display_word(word, progress, show_answer=False)
        
        if is_new:
            print("\n🆕 这是一个新单词")
        else:
            print("\n请回忆这个单词的意思...")
        
        input("\n按回车键查看答案...")
        
        self.display_word(word, progress, show_answer=True)
        
        rating = self.get_rating_from_user()
        
        if rating == -1:
            return False
        elif rating == 0:
            print("单词已跳过")
            return True
        
        self.manager.submit_review(word, progress, rating, is_new)
        self.save_data()
        
        feedback = {
            ReviewRating.AGAIN: "😔 别灰心，明天再来！",
            ReviewRating.HARD: "💪 继续加油，多加复习！",
            ReviewRating.GOOD: "👍 不错！继续保持！",
            ReviewRating.EASY: "🌟 太棒了！你掌握得很好！"
        }
        print(f"\n{feedback.get(rating, '')}")
        
        if progress.next_review_time:
            days = (progress.next_review_time.date() - date.today()).days
            if days == 0:
                print("⏰ 这个单词今天还需要复习")
            elif days == 1:
                print("⏰ 下次复习: 明天")
            else:
                print(f"⏰ 下次复习: {days} 天后")
        
        return True
    
    def start_learning_session(self, include_review: bool = True, include_new: bool = True):
        due_words, new_words = self.manager.get_today_learning_plan()
        
        words_to_learn = []
        
        if include_review and due_words:
            words_to_learn.extend([('review', word, progress) for word, progress in due_words])
        
        if include_new and new_words:
            words_to_learn.extend([('new', word, None) for word in new_words])
        
        if not words_to_learn:
            print("\n🎉 今日没有需要学习的单词！")
            print("可以选择导入更多词库或明天再来。")
            input("\n按回车键返回主菜单...")
            return
        
        total = len(words_to_learn)
        completed = 0
        
        print(f"\n📚 开始学习！共 {total} 个单词")
        
        for word_type, word, progress in words_to_learn:
            self.clear_screen()
            
            if word_type == 'new':
                print(f"\n🆕 新词学习 ({completed + 1}/{total})")
                progress = self.manager.start_learning_new_word(word)
                is_new = True
            else:
                print(f"\n📖 复习单词 ({completed + 1}/{total})")
                is_new = False
            
            continue_learning = self.review_word(word, progress, is_new)
            
            if not continue_learning:
                print("\n学习已暂停，进度已保存")
                break
            
            completed += 1
            
            if completed < total:
                input("\n按回车键继续下一个单词...")
        
        if completed == total:
            print(f"\n🎉 恭喜！已完成今日所有 {total} 个单词的学习！")
        
        input("\n按回车键返回主菜单...")
    
    def import_vocabulary(self):
        self.clear_screen()
        self.print_header("导入词库")
        
        print("支持的格式:")
        print("  - .txt 文件: 每行一个单词，格式为: 英文 中文 [音标] [例句]")
        print("  - .csv 文件: 英文,中文,音标,例句,...")
        print()
        print("示例:")
        print("  hello  你好  [həˈləʊ]")
        print("  apple  苹果  /ˈæpl/  An apple a day keeps doctor away.")
        print()
        
        file_path = input("请输入词库文件路径 (输入 q 取消): ").strip()
        
        if file_path.lower() == 'q':
            return
        
        if not os.path.exists(file_path):
            print(f"\n✗ 文件不存在: {file_path}")
            input("\n按回车键返回...")
            return
        
        try:
            added, skipped = VocabImporter.import_to_vocabulary(
                self.manager.vocabulary,
                file_path,
                skip_duplicates=True
            )
            
            self.save_data()
            
            print(f"\n✓ 导入成功！")
            print(f"  新增单词: {added} 个")
            print(f"  跳过重复: {skipped} 个")
            
        except Exception as e:
            print(f"\n✗ 导入失败: {e}")
        
        input("\n按回车键返回主菜单...")
    
    def set_daily_limit(self):
        self.clear_screen()
        self.print_header("设置每日新词上限")
        
        current_limit = self.manager.config["daily_new_word_limit"]
        print(f"当前每日新词上限: {current_limit} 个")
        print()
        
        try:
            new_limit = input("请输入新的每日新词上限 (输入 q 取消): ").strip()
            
            if new_limit.lower() == 'q':
                return
            
            new_limit_int = int(new_limit)
            if new_limit_int < 1:
                print("\n✗ 每日新词上限至少为 1")
            else:
                self.manager.update_config("daily_new_word_limit", new_limit_int)
                self.save_data()
                print(f"\n✓ 已将每日新词上限设置为 {new_limit_int} 个")
        except ValueError:
            print("\n✗ 请输入有效的数字")
        
        input("\n按回车键返回主菜单...")
    
    def show_detailed_stats(self):
        self.clear_screen()
        self.print_header("详细学习统计")
        
        stats = self.manager.get_statistics()
        
        print("📊 总体统计")
        print("-" * 40)
        print(f"  总词库单词数: {stats['total_words']}")
        print(f"  未学习单词: {stats['new_words']}")
        print(f"  学习中单词: {stats['learning_words']}")
        print(f"  已掌握单词: {stats['mastered_words']}")
        print(f"  已忽略单词: {stats['ignored_words']}")
        print()
        
        print("🔥 学习进度")
        print("-" * 40)
        print(f"  连续打卡天数: {stats['streak_days']} 天")
        print(f"  总复习单词数: {stats['total_reviewed_words']}")
        print(f"  今日待复习: {stats['due_words_today']} 个")
        print()
        
        print("📅 今日统计")
        print("-" * 40)
        print(f"  今日已复习: {stats['today_reviewed']} 个")
        print(f"  今日已学新词: {stats['today_new_learned']} 个")
        if stats['today_reviewed'] > 0:
            print(f"  今日正确率: {stats['today_correct_rate']:.1%}")
        print()
        
        if stats['total_words'] > 0:
            mastery_rate = stats['mastered_words'] / stats['total_words']
            print(f"📈 掌握率: {mastery_rate:.1%}")
        print()
        
        input("按回车键返回主菜单...")
    
    def check_in_and_exit(self):
        self.manager.check_in_today()
        self.save_data()
        
        stats = self.manager.get_statistics()
        
        print("\n" + "="*50)
        print("  🎉 打卡成功！")
        print("="*50)
        print()
        print(f"🔥 连续打卡: {stats['streak_days']} 天")
        print(f"📖 今日复习: {stats['today_reviewed']} 个单词")
        print(f"🆕 今日新词: {stats['today_new_learned']} 个")
        print()
        print("明天继续加油！💪")
        print()
    
    def run(self):
        while True:
            choice = self.show_menu()
            
            if choice == '0':
                self.save_data()
                print("\n再见！👋")
                break
            elif choice == '1':
                self.start_learning_session(include_review=True, include_new=True)
            elif choice == '2':
                self.start_learning_session(include_review=True, include_new=False)
            elif choice == '3':
                self.start_learning_session(include_review=False, include_new=True)
            elif choice == '4':
                self.import_vocabulary()
            elif choice == '5':
                self.set_daily_limit()
            elif choice == '6':
                self.show_detailed_stats()
            elif choice == '7':
                self.check_in_and_exit()
                break
            else:
                print("\n无效选项，请重新选择")
                input("按回车键继续...")


def main():
    app = VocabApp()
    app.run()


if __name__ == "__main__":
    main()
