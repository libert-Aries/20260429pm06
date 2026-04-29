# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import Word, WordProgress, WordStatus
from memory_curve import MemoryCurve, ReviewRating

print("="*60)
print("  测试记忆曲线算法修复")
print("="*60)

progress = WordProgress(word_id=1)
print(f"\n初始状态: review_count={progress.review_count}, interval={progress.interval}")

print("\n[测试 1] 第一次复习，选择 GOOD")
MemoryCurve.update_progress(progress, ReviewRating.GOOD)
print(f"  结果: review_count={progress.review_count}, interval={progress.interval} 天")
print(f"  预期: interval=1 天")
if progress.interval == 1:
    print("  [PASS] 正确！")
else:
    print("  [FAIL] 错误！")
    sys.exit(1)

print("\n[测试 2] 第二次复习，选择 GOOD")
MemoryCurve.update_progress(progress, ReviewRating.GOOD)
print(f"  结果: review_count={progress.review_count}, interval={progress.interval} 天")
print(f"  预期: interval=6 天")
if progress.interval == 6:
    print("  [PASS] 正确！")
else:
    print("  [FAIL] 错误！")
    sys.exit(1)

print("\n[测试 3] 第三次复习，选择 GOOD")
MemoryCurve.update_progress(progress, ReviewRating.GOOD)
print(f"  结果: review_count={progress.review_count}, interval={progress.interval} 天")
print(f"  预期: interval >= 6 天 (6 * 2.5 = 15)")
if progress.interval >= 6:
    print("  [PASS] 正确！")
else:
    print("  [FAIL] 错误！")
    sys.exit(1)

print("\n[测试 4] 选择 AGAIN（陌生）")
progress2 = WordProgress(word_id=2)
MemoryCurve.update_progress(progress2, ReviewRating.AGAIN)
print(f"  结果: interval={progress2.interval} 天")
print(f"  预期: interval=1 天")
if progress2.interval == 1:
    print("  [PASS] 正确！")
else:
    print("  [FAIL] 错误！")
    sys.exit(1)

print("\n" + "="*60)
print("  [ALL PASS] 所有测试通过！")
print("="*60)
