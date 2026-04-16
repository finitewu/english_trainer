#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多样化题型演示
展示8种不同的题型
"""

from symbiont_vocabulary import (
    SymbiontVocabularyTrainer, QuestionGenerator, 
    QuestionType, VocabularyBank
)

def demo_all_question_types():
    """演示所有题型"""
    trainer = SymbiontVocabularyTrainer()
    generator = QuestionGenerator()
    
    print("\n" + "="*70)
    print("🎯 Symbiont 多样化题型演示")
    print("="*70)
    
    # 获取测试单词
    test_words = [
        VocabularyBank.get_word("necessary"),      # 高频难词
        VocabularyBank.get_word("beautiful"),      # 基础词
        VocabularyBank.get_word("affect"),         # 形近词
        VocabularyBank.get_word("environment"),    # 高频难词
    ]
    
    # 演示每种题型
    all_types = [
        (QuestionType.SPELLING, "拼写题 - 看中文写英文"),
        (QuestionType.CHOICE, "选择题 - 看英文选中文"),
        (QuestionType.FILL_BLANK, "填空题 - 句子填空"),
        (QuestionType.MATCHING, "连线题 - 词义匹配"),
        (QuestionType.LISTENING, "听写题 - 根据音标拼写"),
        (QuestionType.SENTENCE, "造句题 - 用单词造句"),
        (QuestionType.ANTONYM, "反义词 - 选择反义词"),
        (QuestionType.COLLOCATION, "搭配题 - 固定搭配"),
    ]
    
    word_idx = 0
    for qtype, desc in all_types:
        word_data = test_words[word_idx % len(test_words)]
        word_idx += 1
        
        print(f"\n{'─'*70}")
        print(f"📚 {desc}")
        print(f"   测试单词: {word_data['word']} ({word_data['meaning']})")
        print(f"{'─'*70}")
        
        # 生成指定类型的题目
        question = generator.generate_question(word_data, question_type=qtype)
        trainer.print_question(question)
        
        # 模拟答案
        if qtype == QuestionType.CHOICE:
            print(f"\n   💬 学生输入: a (或 {question['answer']})")
        elif qtype == QuestionType.MATCHING:
            print(f"\n   💬 学生输入: {question['answer']}")
        elif qtype == QuestionType.SENTENCE:
            print(f"\n   💬 学生输入: This is a beautiful day.")
        else:
            print(f"\n   💬 学生输入: {question['answer']}")
    
    print("\n" + "="*70)
    print("✅ 题型演示完成！")
    print("\n💡 实际使用时，系统会智能选择题型，避免连续重复")
    print("="*70)


def demo_smart_selection():
    """演示智能题型选择"""
    trainer = SymbiontVocabularyTrainer()
    
    print("\n" + "="*70)
    print("🎲 智能题型选择演示（连续10题）")
    print("="*70)
    print("系统会自动避免连续使用相同题型\n")
    
    all_words = VocabularyBank.get_all_words()
    
    for i in range(10):
        word_data = all_words[i % len(all_words)]
        question = trainer.generate_question(word_data)
        
        print(f"第{i+1:2d}题: [{question['type']:8s}] {word_data['word']}")


if __name__ == "__main__":
    demo_all_question_types()
    demo_smart_selection()
