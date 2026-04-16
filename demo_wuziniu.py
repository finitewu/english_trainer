#!/usr/bin/env python3
"""
Symbiont 单词记忆系统 - 吴子牛学习演示
展示真实学生的学习数据和系统响应
"""

from symbiont_vocabulary import SymbiontVocabularyTrainer, VocabularyBank
import json
import os

def demo_wuziniu():
    """演示吴子牛的学习过程"""
    trainer = SymbiontVocabularyTrainer()
    
    print("\n" + "="*60)
    print("🎬 Symbiont 单词记忆 - 吴子牛学习演示")
    print("="*60)
    
    # 找到吴子牛
    student = None
    for s in trainer.list_all_students():
        if s.name == '吴子牛':
            student = s
            break
    
    if not student:
        print("❌ 未找到吴子牛的学生数据")
        print("请先运行: python3 symbiont_vocabulary.py")
        print("选择吴子牛进行练习")
        return
    
    print(f"\n[学生信息]")
    print(f"  姓名: {student.name}")
    print(f"  年级: {student.grade}")
    print(f"  已学单词: {student.total_words} 个")
    print(f"  注册时间: {student.created_at[:10]}")
    
    print(f"\n[当前记忆状态]")
    print("-"*60)
    for word, mem in student.word_memory.items():
        strength = mem.memory_strength
        if strength >= 0.7:
            status = '🟢'
        elif strength >= 0.4:
            status = '🟡'
        else:
            status = '🔴'
        print(f"  {status} {word:15} 强度:{strength:.0%} 复习:{mem.review_count}次")
    
    # 模拟几个典型场景
    print("\n" + "="*60)
    print("[模拟练习场景]")
    print("="*60)
    
    # 场景1: 已经掌握的单词
    print("\n📌 场景1: 复习已掌握单词 (beautiful)")
    word_data = VocabularyBank.get_word('beautiful')
    if word_data:
        print(f"   单词: {word_data['word']} ({word_data['meaning']})")
        print(f"   历史: 复习4次，错误1次，强度86%")
        print(f"   答案: beautiful (✅正确)")
        report = trainer.process_answer(student.id, 'beautiful', 'beautiful')
        if 'error' in report:
            print(f"\n⚠️  {report['error']}")
        else:
            print(f"\n🧠 S1: {report['s1']['reason']}")
            print(f"🔍 S2: 无 - 答对了")
            print(f"🎯 策略: {report['mc2']['action']}")
    
    # 场景2: 形近词混淆
    print("\n" + "-"*60)
    print("\n📌 场景2: 形近词混淆 (advise/advice)")
    word_data = VocabularyBank.get_word('advise')
    if word_data:
        print(f"   单词: {word_data['word']} ({word_data['meaning']})")
        print(f"   历史: 之前把advise和advice混淆过")
        print(f"   答案: advice (❌错误 - 应该是advise)")
        report = trainer.process_answer(student.id, 'advise', 'advice')
        if 'error' in report:
            print(f"\n⚠️  {report['error']}")
        else:
            print(f"\n🧠 S1: {report['s1']['reason']}")
            if report['s2']:
                print(f"🔍 S2: {report['s2']['type'].value}")
                print(f"   💡 {report['hint']}")
            if report.get('llm_exercises'):
                print(f"\n✨ 练习题:")
                for i, ex in enumerate(report['llm_exercises']['exercises'][:2], 1):
                    print(f"   {i}. [{ex['type']}] {ex['question'][:50]}...")
    
    # 场景3: 新单词学习
    print("\n" + "-"*60)
    print("\n📌 场景3: 学习新单词 (quite)")
    word_data = VocabularyBank.get_word('quite')
    if word_data:
        print(f"   单词: {word_data['word']} ({word_data['meaning']})")
        print(f"   历史: 从未学过")
        print(f"   答案: quiet (❌错误 - 和quiet混淆了)")
        report = trainer.process_answer(student.id, 'quite', 'quiet')
        if 'error' in report:
            print(f"\n⚠️  {report['error']}")
        else:
            print(f"\n🧠 S1: {report['s1']['reason']}")
            if report['s2']:
                print(f"🔍 S2: {report['s2']['type'].value}")
                print(f"   💡 {report['hint']}")
            if report.get('llm_exercises'):
                print(f"\n✨ 练习题:")
                for i, ex in enumerate(report['llm_exercises']['exercises'][:2], 1):
                    print(f"   {i}. [{ex['type']}] {ex['question'][:50]}...")
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("\n💡 说明:")
    print("   • 吴子牛已经学了10个单词")
    print("   • 系统根据历史表现选择下一个单词")
    print("   • 答错后给出针对性练习")
    print("   • 避免连续重复同一单词")

if __name__ == "__main__":
    demo_wuziniu()
