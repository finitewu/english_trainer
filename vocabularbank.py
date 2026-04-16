#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vocabulary Bank - 词汇库管理
为 Symbiont English 提供单词数据
"""

import json
import os
from typing import Dict, List, Optional, Set


class VocabularyBank:
    """词汇库 - 从 JSON 文件读取"""

    def __init__(self):
        self.data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data",
            "vocabularbank.json"
        )
        self._data = {"vocabularies": []}
        self._load_data()

    def _load_data(self):
        """从 JSON 文件加载词汇数据"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self._data = json.load(f)

    def get_all_words(self) -> List[Dict]:
        """获取所有单词"""
        return self._data.get("vocabularies", [])

    def get_word(self, word: str) -> Optional[Dict]:
        """获取特定单词"""
        for w in self.get_all_words():
            if w["word"].lower() == word.lower():
                return w
        return None

    def get_words_by_book(self, book: str) -> List[Dict]:
        """按教材获取单词"""
        return [w for w in self.get_all_words() if w.get("book") == book]

    def get_words_by_unit(self, book: str, unit: str) -> List[Dict]:
        """按单元获取单词"""
        return [w for w in self.get_all_words() 
                if w.get("book") == book and w.get("unit") == unit]

    def get_similar_words(self, word: str) -> List[str]:
        """获取形近词"""
        word_data = self.get_word(word)
        if not word_data:
            return []
        
        similar = word_data.get("similar", [])
        if isinstance(similar, str):
            return [similar]
        return similar

    def get_word_count(self) -> int:
        """获取词汇总数"""
        return len(self.get_all_words())

    def get_books(self) -> List[str]:
        """获取所有教材"""
        books = set()
        for w in self.get_all_words():
            if w.get("book"):
                books.add(w["book"])
        return sorted(list(books))

    def add_word(self, word_data: Dict) -> bool:
        """添加单词"""
        if self.get_word(word_data["word"]):
            print(f"⚠️ 单词 '{word_data['word']}' 已存在")
            return False

        self._data["vocabularies"].append(word_data)
        self._save_data()
        return True

    def _save_data(self):
        """保存到 JSON"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)


# 便捷函数
def get_all_words() -> List[Dict]:
    return VocabularyBank().get_all_words()


def get_word(word: str) -> Optional[Dict]:
    return VocabularyBank().get_word(word)


if __name__ == "__main__":
    bank = VocabularyBank()
    print("📚 词汇库统计:")
    print(f"   总词汇量: {bank.get_word_count()} 个")
    print(f"   教材: {bank.get_books()}")
