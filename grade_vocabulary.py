#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
年级词汇配置表
从 JSON 文件读取各年级词汇配置
"""

import json
import os
from typing import Dict, List, Set


class GradeVocabulary:
    """年级词汇配置 - 从 JSON 读取"""

    _instance = None
    _data = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        """从 JSON 文件加载数据"""
        data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data",
            "grade_vocabulary.json"
        )

        if not os.path.exists(data_file):
            self._data = {"grades": {}}
            return

        with open(data_file, 'r', encoding='utf-8') as f:
            self._data = json.load(f)

    def get_grade_words(self, grade: str) -> List[str]:
        """获取指定年级的词汇列表"""
        # 精确匹配
        if grade in self._data.get("grades", {}):
            return self._data["grades"][grade].get("words", [])

        # 模糊匹配
        grade_mapping = {
            "七年级": "初一",
            "八年级": "初二",
            "九年级": "初三",
            "十年级": "高一",
            "十一年级": "高二",
            "十二年级": "高三",
            "七": "初一",
            "八": "初二",
            "九": "初三",
            "10": "高一",
            "11": "高二",
            "12": "高三",
        }

        mapped = grade_mapping.get(grade)
        if mapped and mapped in self._data.get("grades", {}):
            return self._data["grades"][mapped].get("words", [])

        # 默认返回初一词汇
        return self._data.get("grades", {}).get("初一", {}).get("words", [])

    def get_all_grades(self) -> List[str]:
        """获取所有年级列表"""
        return list(self._data.get("grades", {}).keys())

    def get_grade_description(self, grade: str) -> str:
        """获取年级描述"""
        if grade in self._data.get("grades", {}):
            return self._data["grades"][grade].get("description", "")
        return ""

    def get_new_words(self, grade: str, existing_words: Set[str]) -> List[str]:
        """获取某个年级中新词汇（排除已存在的）"""
        grade_words = self.get_grade_words(grade)
        return [w for w in grade_words if w.lower() not in {x.lower() for x in existing_words}]

    def classify_words(self, words: List[str]) -> Dict[str, List[str]]:
        """将词汇分类"""
        from vocabularbank import VocabularyBank

        bank = VocabularyBank()
        bank_words = {w["word"].lower(): w for w in bank.get_all_words()}

        result = {
            "similar_form": [],
            "high_frequency": [],
            "basic": []
        }

        for word in words:
            word_lower = word.lower()

            if word_lower in bank_words:
                category = bank_words[word_lower].get("category", "basic")
                if category in result:
                    result[category].append(word)
            else:
                result["basic"].append(word)

        return result


def get_student_grade_from_file(student_id: str = None) -> str:
    """
    从学生数据文件读取年级信息

    Args:
        student_id: 学生ID，如果为 None 则读取第一个学生

    Returns:
        年级字符串，未找到返回 "初一"
    """
    import glob

    data_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "students"
    )

    if not os.path.exists(data_dir):
        return "初一"

    # 查找学生文件
    if student_id:
        student_file = os.path.join(data_dir, f"{student_id}.json")
        if os.path.exists(student_file):
            with open(student_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("grade", "初一")

    # 读取第一个学生
    student_files = glob.glob(os.path.join(data_dir, "stu_*.json"))
    if student_files:
        with open(student_files[0], 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("grade", "初一")

    return "初一"


def main():
    """演示"""
    print("📚 年级词汇配置")
    print("="*60)

    gv = GradeVocabulary()
    grades = gv.get_all_grades()
    print(f"支持年级: {', '.join(grades)}")

    print("\n" + "-"*60)
    for grade in grades:
        words = gv.get_grade_words(grade)
        desc = gv.get_grade_description(grade)
        print(f"{grade} ({desc}): {len(words)} 个词汇")

    print("\n" + "-"*60)
    grade = get_student_grade_from_file()
    print(f"📖 从学生数据读取的年级: {grade}")


if __name__ == "__main__":
    main()
