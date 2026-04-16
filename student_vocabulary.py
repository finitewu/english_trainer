#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生词汇表管理器
每个学生有自己的词汇表，关联到全局词汇库
"""

import json
import os
from typing import Dict, List, Optional, Set
from datetime import datetime
from dataclasses import dataclass, field, asdict


@dataclass
class WordMemory:
    """单词记忆状态"""
    word: str
    meaning: str = ""
    last_review: Optional[str] = None
    review_count: int = 0
    error_count: int = 0
    memory_strength: float = 0.0
    forgetting_type: Optional[str] = None
    error_patterns: List[str] = field(default_factory=list)
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Student:
    """学生信息"""
    id: str
    name: str
    grade: str
    vocabulary_ids: List[str] = field(default_factory=list)  # 词汇库中的ID列表
    word_memory: Dict[str, Dict] = field(default_factory=dict)  # word -> memory data
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def total_words(self) -> int:
        """已学习的单词总数"""
        return len(self.vocabulary_ids)

    @property
    def learned_words(self) -> int:
        """已学习的单词数（有记忆记录的）"""
        return len(self.word_memory)


class StudentVocabularyManager:
    """
    学生词汇表管理器

    每个学生有一个独立的词汇表，关联到全局词汇库
    学生词汇表结构:
    {
        "id": "stu_xxx",
        "name": "小明",
        "grade": "初一",
        "vocabulary_ids": ["word1", "word2", ...],  # 词汇库中的单词
        "word_memory": {
            "word1": {...},  # 记忆数据
            ...
        }
    }
    """

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir or os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data",
            "students"
        )
        os.makedirs(self.data_dir, exist_ok=True)

    def _get_student_file(self, student_id: str) -> str:
        """获取学生数据文件路径"""
        return os.path.join(self.data_dir, f"{student_id}.json")

    def create_student(self, name: str, grade: str) -> Student:
        """创建新学生"""
        student_id = f"stu_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        student = Student(
            id=student_id,
            name=name,
            grade=grade
        )
        self.save_student(student)
        return student

    def load_student(self, student_id: str) -> Optional[Student]:
        """加载学生数据"""
        student_file = self._get_student_file(student_id)
        if not os.path.exists(student_file):
            return None

        with open(student_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return Student(**data)

    def save_student(self, student: Student):
        """保存学生数据"""
        student_file = self._get_student_file(student.id)
        with open(student_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(student), f, ensure_ascii=False, indent=2)

    def list_students(self) -> List[Student]:
        """列出所有学生"""
        import glob
        students = []

        for student_file in glob.glob(os.path.join(self.data_dir, "stu_*.json")):
            with open(student_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                students.append(Student(**data))

        return students

    def add_vocabulary(self, student_id: str, word: str, meaning: str = "") -> bool:
        """
        向学生词汇表添加单词

        Args:
            student_id: 学生ID
            word: 单词
            meaning: 中文意思（可选，会从词汇库获取）

        Returns:
            是否添加成功
        """
        student = self.load_student(student_id)
        if not student:
            return False

        # 检查是否已存在
        if word in student.vocabulary_ids:
            return False

        # 如果没有提供意思，尝试从词汇库获取
        if not meaning:
            from vocabularbank import VocabularyBank
            bank = VocabularyBank()
            word_data = bank.get_word(word)
            if word_data:
                meaning = word_data.get("meaning", "")

        # 添加到词汇表
        student.vocabulary_ids.append(word)

        # 初始化记忆数据
        student.word_memory[word] = {
            "word": word,
            "meaning": meaning,
            "last_review": None,
            "review_count": 0,
            "error_count": 0,
            "memory_strength": 0.0,
            "forgetting_type": None,
            "error_patterns": [],
            "added_at": datetime.now().isoformat()
        }

        self.save_student(student)
        return True

    def add_vocabulary_batch(self, student_id: str, words: List[str]) -> int:
        """批量添加词汇"""
        count = 0
        for word in words:
            if self.add_vocabulary(student_id, word):
                count += 1
        return count

    def remove_vocabulary(self, student_id: str, word: str) -> bool:
        """从学生词汇表移除单词"""
        student = self.load_student(student_id)
        if not student:
            return False

        if word not in student.vocabulary_ids:
            return False

        student.vocabulary_ids.remove(word)
        if word in student.word_memory:
            del student.word_memory[word]

        self.save_student(student)
        return True

    def get_student_vocabulary(self, student_id: str) -> List[Dict]:
        """获取学生的完整词汇表（含记忆数据）"""
        from vocabularbank import VocabularyBank

        student = self.load_student(student_id)
        if not student:
            return []

        bank = VocabularyBank()

        result = []
        for word in student.vocabulary_ids:
            word_data = bank.get_word(word)
            memory = student.word_memory.get(word, {})

            if word_data:
                result.append({
                    **word_data,
                    "memory": memory
                })
            else:
                result.append({
                    "word": word,
                    "meaning": memory.get("meaning", ""),
                    "category": "unknown",
                    "memory": memory
                })

        return result

    def get_learning_stats(self, student_id: str) -> Dict:
        """获取学习统计"""
        student = self.load_student(student_id)
        if not student:
            return {}

        from vocabularbank import VocabularyBank
        bank = VocabularyBank()

        stats = {
            "total_vocabulary": len(student.vocabulary_ids),
            "learned": len(student.word_memory),
            "reviewed": sum(1 for m in student.word_memory.values() if m.get("review_count", 0) > 0),
            "mastered": sum(1 for m in student.word_memory.values() if m.get("memory_strength", 0) > 0.7),
            "by_category": {}
        }

        # 按分类统计
        for word in student.vocabulary_ids:
            word_data = bank.get_word(word)
            category = word_data.get("category", "unknown") if word_data else "unknown"
            stats["by_category"][category] = stats["by_category"].get(category, 0) + 1

        return stats


def init_student_vocabulary_from_grade(student_id: str, grade: str) -> int:
    """
    初始化学生词汇表 - 从年级词汇表导入

    Args:
        student_id: 学生ID
        grade: 年级

    Returns:
        导入的词汇数量
    """
    from grade_vocabulary import GradeVocabulary
    from vocabularbank import VocabularyBank

    manager = StudentVocabularyManager()
    gv = GradeVocabulary()
    bank = VocabularyBank()

    # 获取年级词汇
    grade_words = gv.get_grade_words(grade)

    # 过滤已存在的词汇
    existing = bank.get_all_word_strings()
    new_words = [w for w in grade_words if w.lower() not in existing]

    # 批量添加
    return manager.add_vocabulary_batch(student_id, new_words)


def main():
    """演示"""
    print("📚 学生词汇表管理器")
    print("="*60)

    manager = StudentVocabularyManager()

    # 列出所有学生
    students = manager.list_students()
    print(f"\n学生数量: {len(students)}")

    for student in students[:3]:  # 只显示前3个
        print(f"  - {student.name} ({student.grade}): {student.total_words} 个词汇")

    if students:
        # 显示第一个学生的学习统计
        student = students[0]
        stats = manager.get_learning_stats(student.id)
        print(f"\n📊 {student.name} 学习统计:")
        print(f"   词汇总数: {stats.get('total_vocabulary', 0)}")
        print(f"   已学习: {stats.get('learned', 0)}")
        print(f"   已复习: {stats.get('reviewed', 0)}")
        print(f"   已掌握: {stats.get('mastered', 0)}")
        print(f"   按分类: {stats.get('by_category', {})}")


if __name__ == "__main__":
    main()
