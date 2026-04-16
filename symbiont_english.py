#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbiont English Learning System v3.0
基于五层认知架构 + SM-2 算法的英语单词记忆系统

架构：Knowledge → Skill → Experience → Judgement → Strategy
       ↓              ↓           ↓            ↓
      S1(直觉) → MC1(评估) → S2(分析) → MC2(决策) → MC3(监控)

SM-2 升级：Skill 层使用经过验证的间隔重复算法
"""

import json
import random
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum


# ==================== 错误模式分类 ====================

class ErrorPattern(Enum):
    """18种错误模式分类"""
    # 拼写类 (Spelling)
    MISSING_LETTER = "漏写字母"           # necssary
    EXTRA_LETTER = "多写字母"             # neccessary
    WRONG_LETTER = "错写字母"             # necsesary
    LETTER_ORDER = "字母顺序错误"          # necssary
    
    # 形近词混淆 (Similar Form)
    SIMILAR_SPELLING = "形近词拼写混淆"     # affect/effect
    SIMILAR_MEANING = "近义词混淆"          # say/tell/speak
    
    # 词义类 (Meaning)
    MEANING_VAGUE = "词义模糊"              # 只记得大概
    MEANING_WRONG = "词义错误"              # 记成了别的意思
    CHOICE_WRONG = "中文选择错误"           # 多个意思选错
    
    # 用法类 (Usage)
    COLLOCATION_WRONG = "搭配错误"          # make/do 混淆
    GRAMMAR_WRONG = "语法形式错误"          # 时态、单复数
    
    # 发音类 (Pronunciation)
    SILENT_LETTER = "不发音字母错误"        # 忽略 silent e
    STRESS_WRONG = "重音位置错误"           # 重音记错
    
    # 记忆类 (Memory)
    COMPLETE_BLANK = "完全空白"             # 完全想不起来
    FAMILIAR_BUT_CANT_RECALL = "熟悉但想不起" # 眼熟但写不出
    CONFUSE_WITH_OTHER = "与其他词混淆"      # 记成了别的词
    
    # 其他
    TYPO = "手误/打字错误"                  # 会写但打错
    UNKNOWN = "未知原因"


# ==================== 数据模型 ====================

@dataclass
class WordMemory:
    """单词记忆状态 (Knowledge Layer)"""
    word: str
    meaning: str
    
    # SM-2 算法参数
    ef: float = 2.5              # ease factor，初始值 2.5
    interval: int = 0            # 当前间隔（天）
    repetitions: int = 0         # 连续成功次数
    
    # 认知状态
    cognitive_level: int = 0     # 0-6 认知层级
    last_review: Optional[str] = None
    review_count: int = 0
    error_count: int = 0
    
    # 错误模式历史
    error_patterns: List[str] = field(default_factory=list)
    primary_error: Optional[str] = None
    
    # 元认知追踪
    prediction_accuracy: float = 0.0  # S1预测准确度
    
    def to_dict(self) -> Dict:
        return {
            "word": self.word,
            "meaning": self.meaning,
            "ef": self.ef,
            "interval": self.interval,
            "repetitions": self.repetitions,
            "cognitive_level": self.cognitive_level,
            "last_review": self.last_review,
            "review_count": self.review_count,
            "error_count": self.error_count,
            "error_patterns": self.error_patterns,
            "primary_error": self.primary_error,
            "prediction_accuracy": self.prediction_accuracy
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "WordMemory":
        return cls(**data)


@dataclass
class Student:
    """学生信息"""
    id: str
    name: str
    grade: str
    word_memory: Dict[str, WordMemory] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    @property
    def total_words(self) -> int:
        return len(self.word_memory)
    
    @property
    def mastered_words(self) -> int:
        """掌握良好的单词数（EF >= 2.5 且 interval >= 7）"""
        return sum(1 for m in self.word_memory.values() 
                   if m.ef >= 2.5 and m.interval >= 7)
    
    @property
    def weak_words(self) -> List[str]:
        """薄弱单词列表（EF < 2.0 或 error_count >= 3）"""
        return [w for w, m in self.word_memory.items() 
                if m.ef < 2.0 or m.error_count >= 3]


# ==================== 词汇库 ====================

class VocabularyBank:
    """词汇库管理"""
    
    def __init__(self):
        self.data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data", "vocabularbank.json"
        )
        self._data = {"vocabularies": []}
        self._load()
    
    def _load(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self._data = json.load(f)
    
    def get_all_words(self) -> List[Dict]:
        return self._data.get("vocabularies", [])
    
    def get_word(self, word: str) -> Optional[Dict]:
        for w in self.get_all_words():
            if w["word"].lower() == word.lower():
                return w
        return None
    
    def get_words_by_book(self, book: str) -> List[Dict]:
        """按教材获取单词"""
        return [w for w in self.get_all_words() if w.get("book") == book]
    
    def get_similar_words(self, word: str) -> List[str]:
        """获取形近词列表"""
        word_data = self.get_word(word)
        if word_data and "similar" in word_data:
            similar = word_data["similar"]
            if isinstance(similar, list):
                return similar
            return [similar]
        return []


# ==================== SM-2 算法 (Skill Layer) ====================

class SM2Scheduler:
    """
    SM-2 间隔重复算法
    基于 SuperMemo-2 算法，经过验证的遗忘曲线拟合
    """
    
    # 错误模式到初始 EF 的映射
    ERROR_EF_MAP = {
        ErrorPattern.COMPLETE_BLANK: 1.3,
        ErrorPattern.FAMILIAR_BUT_CANT_RECALL: 1.7,
        ErrorPattern.MISSING_LETTER: 1.8,
        ErrorPattern.EXTRA_LETTER: 1.8,
        ErrorPattern.WRONG_LETTER: 1.9,
        ErrorPattern.SIMILAR_SPELLING: 2.0,
        ErrorPattern.MEANING_VAGUE: 2.2,
        ErrorPattern.MEANING_WRONG: 1.8,
        ErrorPattern.COLLOCATION_WRONG: 2.1,
        ErrorPattern.UNKNOWN: 2.0,
    }
    
    @classmethod
    def get_initial_ef(cls, error_pattern: Optional[ErrorPattern] = None) -> float:
        """根据错误模式获取初始 EF"""
        if error_pattern is None:
            return 2.5
        return cls.ERROR_EF_MAP.get(error_pattern, 2.0)
    
    @classmethod
    def calculate_interval(cls, memory: WordMemory, 
                          quality: int) -> Tuple[int, float, int]:
        """
        计算下次复习间隔
        
        Args:
            memory: 单词记忆状态
            quality: 答题质量 (0-5)
                   0=完全不会, 1=几乎不会, 2=犹豫后答对, 
                   3=有点犹豫, 4=基本确定, 5=完全确定
        
        Returns:
            (interval_days, new_ef, new_repetitions)
        """
        ef = memory.ef
        repetitions = memory.repetitions
        
        # 质量 < 3 时，重置 repetitions
        if quality < 3:
            repetitions = 0
            interval = 1
        else:
            # 更新 repetitions
            repetitions += 1
            
            # 计算间隔
            if repetitions == 1:
                interval = 1
            elif repetitions == 2:
                interval = 6
            else:
                interval = int(memory.interval * ef)
        
        # 更新 EF
        new_ef = ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        new_ef = max(1.3, new_ef)  # EF 最小值 1.3
        
        return interval, new_ef, repetitions
    
    @classmethod
    def quality_from_result(cls, is_correct: bool, 
                           error_pattern: Optional[ErrorPattern] = None) -> int:
        """
        根据答题结果和错误模式推断 quality
        用于无法直接获取用户 quality 评分的情况
        """
        if is_correct:
            return 4  # 假设基本确定
        
        # 根据错误类型推断
        if error_pattern == ErrorPattern.COMPLETE_BLANK:
            return 0
        elif error_pattern in [ErrorPattern.FAMILIAR_BUT_CANT_RECALL]:
            return 1
        elif error_pattern in [ErrorPattern.MISSING_LETTER, 
                              ErrorPattern.EXTRA_LETTER,
                              ErrorPattern.WRONG_LETTER]:
            return 2
        else:
            return 2


# ==================== S1: 直觉认知层 ====================

class S1Intuition:
    """
    S1 系统1 - 快速直觉判断
    模拟用户对单词的第一反应
    """
    
    def predict(self, memory: WordMemory) -> Dict:
        """
        预测用户对单词的直觉状态
        
        Returns:
            {
                "status": "confident" / "hesitant" / "blank",
                "confidence": float,
                "predicted_recall": bool,
                "activation": float
            }
        """
        # 基于 SM-2 参数计算记忆激活度
        if memory.review_count == 0:
            return {
                "status": "blank",
                "confidence": 0.0,
                "predicted_recall": False,
                "activation": 0.0
            }
        
        # 计算距离上次复习的时间
        if memory.last_review:
            last = datetime.fromisoformat(memory.last_review)
            days_passed = (datetime.now() - last).days
        else:
            days_passed = 999
        
        # 基于 EF 和间隔计算激活度
        if memory.interval == 0:
            activation = 0.5
        else:
            # 在间隔期内，激活度较高；超过间隔期，快速下降
            ratio = days_passed / max(memory.interval, 1)
            if ratio <= 1:
                activation = 0.8 + 0.2 * (1 - ratio)
            else:
                activation = max(0.1, 0.8 * (0.5 ** (ratio - 1)))
        
        # EF 也影响信心
        ef_boost = (memory.ef - 1.3) / 2.0  # 1.3->0, 3.3->1
        activation = min(1.0, activation * (0.8 + 0.2 * ef_boost))
        
        # 错误历史惩罚
        error_penalty = min(0.3, memory.error_count * 0.05)
        activation = max(0.0, activation - error_penalty)
        
        # 映射到状态
        if activation > 0.7:
            return {
                "status": "confident",
                "confidence": activation,
                "predicted_recall": True,
                "activation": activation
            }
        elif activation > 0.3:
            return {
                "status": "hesitant",
                "confidence": activation,
                "predicted_recall": random.random() < activation,
                "activation": activation
            }
        else:
            return {
                "status": "blank",
                "confidence": activation,
                "predicted_recall": False,
                "activation": activation
            }


# ==================== S2: 错误分析层 ====================

class S2ErrorAnalyzer:
    """
    S2 系统2 - 深度错误分析
    分析错误原因，生成针对性练习
    """
    
    def analyze(self, word: str, user_answer: str, 
                correct_answer: str, word_data: Optional[Dict]) -> Dict:
        """
        分析用户答案，识别错误模式
        
        Returns:
            {
                "error_pattern": ErrorPattern,
                "analysis": str,
                "recommended_exercise": str,
                "distractors": List[str]
            }
        """
        user = user_answer.lower().strip()
        correct = correct_answer.lower().strip()
        
        # 完全正确
        if user == correct:
            return {
                "error_pattern": None,
                "analysis": "回答正确",
                "recommended_exercise": "standard",
                "distractors": []
            }
        
        # 完全空白
        if not user:
            return {
                "error_pattern": ErrorPattern.COMPLETE_BLANK,
                "analysis": "完全想不起来，需要重新学习",
                "recommended_exercise": "relearn",
                "distractors": []
            }
        
        # 检查形近词混淆
        if word_data and "similar" in word_data:
            similar = word_data["similar"]
            if isinstance(similar, list):
                if user in [s.lower() for s in similar]:
                    return {
                        "error_pattern": ErrorPattern.SIMILAR_SPELLING,
                        "analysis": f"与形近词 {similar} 混淆",
                        "recommended_exercise": "contrast",
                        "distractors": similar
                    }
            elif user == similar.lower():
                return {
                    "error_pattern": ErrorPattern.SIMILAR_SPELLING,
                    "analysis": f"与形近词 {similar} 混淆",
                    "recommended_exercise": "contrast",
                    "distractors": [similar]
                }
        
        # 拼写错误分析
        if len(user) == len(correct):
            diff_positions = [i for i, (u, c) in enumerate(zip(user, correct)) if u != c]
            if len(diff_positions) == 1:
                return {
                    "error_pattern": ErrorPattern.WRONG_LETTER,
                    "analysis": f"第{diff_positions[0]+1}个字母错误",
                    "recommended_exercise": "spelling_focus",
                    "distractors": [user]
                }
            elif len(diff_positions) == 2:
                # 检查是否交换
                i, j = diff_positions
                if user[i] == correct[j] and user[j] == correct[i]:
                    return {
                        "error_pattern": ErrorPattern.LETTER_ORDER,
                        "analysis": f"第{i+1}和第{j+1}个字母顺序错误",
                        "recommended_exercise": "spelling_focus",
                        "distractors": [user]
                    }
        
        # 多写字母
        if len(user) > len(correct):
            # 检查是否只是多了一个字母
            for i in range(len(user)):
                test = user[:i] + user[i+1:]
                if test == correct:
                    return {
                        "error_pattern": ErrorPattern.EXTRA_LETTER,
                        "analysis": f"多了一个字母 '{user[i]}' 在第{i+1}位",
                        "recommended_exercise": "spelling_focus",
                        "distractors": [user]
                    }
        
        # 漏写字母
        if len(user) < len(correct):
            # 检查是否只是少了一个字母
            for i in range(len(correct)):
                test = correct[:i] + correct[i+1:]
                if test == user:
                    return {
                        "error_pattern": ErrorPattern.MISSING_LETTER,
                        "analysis": f"漏写了字母 '{correct[i]}' 在第{i+1}位",
                        "recommended_exercise": "spelling_focus",
                        "distractors": [user]
                    }
        
        # 其他拼写错误
        return {
            "error_pattern": ErrorPattern.UNKNOWN,
            "analysis": "拼写错误",
            "recommended_exercise": "standard",
            "distractors": [user]
        }


# ==================== MC1: 记忆评估 ====================

class MC1Evaluator:
    """
    MC1 - 记忆可靠性评估
    综合 S1 预测和实际表现
    """
    
    def evaluate(self, s1_result: Dict, is_correct: bool,
                memory: WordMemory) -> Dict:
        """
        评估记忆可靠性
        
        Returns:
            {
                "reliability": float,  # 0-1
                "confidence": float,
                "upgrade_ready": bool,
                "needs_review": bool
            }
        """
        # 基于 SM-2 的 EF 和 interval 评估
        ef_score = min(1.0, (memory.ef - 1.3) / 1.5)  # 1.3->0, 2.8->1
        interval_score = min(1.0, memory.interval / 21)  # 21天为满分
        
        # 最近表现
        recent = memory.error_patterns[-5:] if memory.error_patterns else []
        recent_correct = recent.count("correct")
        recent_score = recent_correct / max(len(recent), 1)
        
        # S1 预测准确度
        s1_correct = (s1_result["predicted_recall"] == is_correct)
        s1_accuracy = 1.0 if s1_correct else 0.3
        
        # 综合可靠性
        reliability = (
            ef_score * 0.3 +
            interval_score * 0.2 +
            recent_score * 0.2 +
            s1_accuracy * 0.3
        )
        
        return {
            "reliability": round(reliability, 2),
            "confidence": round(s1_result["confidence"], 2),
            "upgrade_ready": reliability > 0.7 and is_correct,
            "needs_review": reliability < 0.4 or not is_correct,
            "ef_score": round(ef_score, 2),
            "interval_score": round(interval_score, 2)
        }


# ==================== MC2: 决策路由 ====================

class MC2Router:
    """
    MC2 - 复习策略路由
    根据评估结果决定下一步
    """
    
    def route(self, mc1_result: Dict, error_analysis: Dict,
             memory: WordMemory) -> Dict:
        """
        决定复习策略
        
        Returns:
            {
                "action": str,
                "next_interval": int,
                "exercise_type": str,
                "message": str
            }
        """
        reliability = mc1_result["reliability"]
        error_pattern = error_analysis.get("error_pattern")
        
        # 高可靠性 - 延长间隔
        if reliability > 0.7:
            return {
                "action": "extend",
                "next_interval": min(memory.interval * 2, 30),
                "exercise_type": "quick_review",
                "message": "掌握良好，延长复习间隔"
            }
        
        # 中等可靠性 - 针对性练习
        if reliability > 0.4:
            if error_pattern == ErrorPattern.SIMILAR_SPELLING:
                return {
                    "action": "contrast",
                    "next_interval": max(1, memory.interval),
                    "exercise_type": "contrast_drill",
                    "message": "形近词对比练习"
                }
            elif error_pattern in [ErrorPattern.MISSING_LETTER, 
                                  ErrorPattern.EXTRA_LETTER,
                                  ErrorPattern.WRONG_LETTER]:
                return {
                    "action": "spelling_focus",
                    "next_interval": max(1, memory.interval // 2),
                    "exercise_type": "spelling_drill",
                    "message": "拼写专项练习"
                }
            else:
                return {
                    "action": "standard",
                    "next_interval": max(1, memory.interval),
                    "exercise_type": "standard_review",
                    "message": "标准复习"
                }
        
        # 低可靠性 - 重新学习
        return {
            "action": "relearn",
            "next_interval": 1,
            "exercise_type": "intensive",
            "message": "需要重新学习"
        }


# ==================== MC3: 监控预警 ====================

class MC3Monitor:
    """
    MC3 - 遗忘监控
    识别高风险单词
    """
    
    def check(self, memory: WordMemory) -> Dict:
        """
        检查单词状态
        
        Returns:
            {
                "risk_level": "low" / "medium" / "high",
                "alerts": List[str],
                "recommendation": str
            }
        """
        alerts = []
        
        # 检查1：连续错误
        recent = memory.error_patterns[-3:] if memory.error_patterns else []
        if recent.count("correct") == 0 and len(recent) >= 2:
            alerts.append("连续多次错误")
        
        # 检查2：EF 过低
        if memory.ef < 1.5:
            alerts.append("记忆稳定性极低")
        
        # 检查3：长期未复习
        if memory.last_review:
            last = datetime.fromisoformat(memory.last_review)
            days = (datetime.now() - last).days
            if days > memory.interval * 2:
                alerts.append("严重超期未复习")
        
        # 检查4：错误率过高
        if memory.review_count >= 5:
            error_rate = memory.error_count / memory.review_count
            if error_rate > 0.5:
                alerts.append("错误率过高")
        
        # 确定风险等级
        if len(alerts) >= 2:
            risk = "high"
        elif len(alerts) == 1:
            risk = "medium"
        else:
            risk = "low"
        
        # 生成建议
        if risk == "high":
            rec = "建议标记为重点单词，增加练习频率"
        elif risk == "medium":
            rec = "建议近期安排复习"
        else:
            rec = "按计划复习即可"
        
        return {
            "risk_level": risk,
            "alerts": alerts,
            "recommendation": rec
        }


# ==================== 题目生成器 ====================

class QuestionGenerator:
    """
    题目生成器 (Experience Layer)
    根据错误模式生成针对性题目
    """
    
    def __init__(self, vocab_bank: VocabularyBank):
        self.vocab = vocab_bank
    
    def generate(self, word_data: Dict, 
                error_pattern: Optional[ErrorPattern] = None,
                exercise_type: str = "standard") -> Dict:
        """生成一道题目"""
        
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 根据练习类型选择题型
        if exercise_type == "contrast_drill":
            return self._generate_contrast(word_data)
        elif exercise_type == "spelling_drill":
            return self._generate_spelling_focus(word_data, error_pattern)
        elif exercise_type == "quick_review":
            return self._generate_choice(word_data)
        else:
            return self._generate_spelling(word_data)
    
    def _generate_spelling(self, word_data: Dict) -> Dict:
        """拼写题"""
        return {
            "type": "spelling",
            "prompt": f"请拼写单词",
            "word": word_data["word"],
            "meaning": word_data["meaning"],
            "hint": word_data.get("hint", ""),
            "check_type": "exact"
        }
    
    def _generate_choice(self, word_data: Dict) -> Dict:
        """选择题"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 生成干扰项
        all_words = self.vocab.get_all_words()
        distractors = random.sample(
            [w["word"] for w in all_words if w["word"] != word], 
            min(3, len(all_words) - 1)
        )
        options = [word] + distractors
        random.shuffle(options)
        
        return {
            "type": "choice",
            "prompt": f"选择正确的英文单词",
            "meaning": meaning,
            "options": options,
            "answer": word,
            "check_type": "choice"
        }
    
    def _generate_contrast(self, word_data: Dict) -> Dict:
        """形近词对比题"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        similar = word_data.get("similar", [])
        
        if isinstance(similar, str):
            similar = [similar]
        
        if similar:
            sim_word = similar[0]
            sim_data = self.vocab.get_word(sim_word)
            sim_meaning = sim_data["meaning"] if sim_data else ""
            
            return {
                "type": "contrast",
                "prompt": f"选择正确的单词填空",
                "sentence": f"The weather will _____ our plans. (影响)",
                "options": [word, sim_word, "accept", "except"],
                "answer": word,
                "hint": f"{word}: {meaning} vs {sim_word}: {sim_meaning}",
                "check_type": "choice"
            }
        
        return self._generate_spelling(word_data)
    
    def _generate_spelling_focus(self, word_data: Dict,
                                 error_pattern: Optional[ErrorPattern]) -> Dict:
        """拼写重点题 - 遮盖易错部分"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 识别难点字母
        masked = self._mask_difficult(word)
        
        return {
            "type": "fill_blank",
            "prompt": f"补全单词 ({meaning})",
            "masked": masked,
            "answer": word,
            "hint": word_data.get("hint", "注意拼写"),
            "check_type": "exact"
        }
    
    def _mask_difficult(self, word: str) -> str:
        """遮盖难点字母"""
        # 常见难点模式
        patterns = ["cc", "ss", "rr", "tion", "sion", "ough", "igh"]
        
        for p in patterns:
            if p in word.lower():
                return word.replace(p, "_" * len(p), 1)
        
        # 默认遮盖中间
        if len(word) > 4:
            return word[:2] + "_" * (len(word) - 4) + word[-2:]
        return word[0] + "_" * (len(word) - 2) + word[-1]


# ==================== 主控制器 ====================

class SymbiontEnglishTrainer:
    """Symbiont 英语训练器主类"""
    
    def __init__(self, data_file: str = "student_data.json"):
        self.data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            data_file
        )
        
        # 初始化组件
        self.vocab = VocabularyBank()
        self.s1 = S1Intuition()
        self.s2 = S2ErrorAnalyzer()
        self.mc1 = MC1Evaluator()
        self.mc2 = MC2Router()
        self.mc3 = MC3Monitor()
        self.question_gen = QuestionGenerator(self.vocab)
        
        # 加载学生数据
        self.students: Dict[str, Student] = {}
        self._load_data()
    
    def _load_data(self):
        """加载学生数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for s_data in data.get("students", []):
                        student = Student(
                            id=s_data["id"],
                            name=s_data["name"],
                            grade=s_data["grade"],
                            created_at=s_data.get("created_at", datetime.now().isoformat())
                        )
                        for word, m_data in s_data.get("word_memory", {}).items():
                            student.word_memory[word] = WordMemory.from_dict(m_data)
                        self.students[student.id] = student
            except Exception as e:
                print(f"加载数据失败: {e}")
    
    def _save_data(self):
        """保存学生数据"""
        data = {"students": []}
        for student in self.students.values():
            s_data = {
                "id": student.id,
                "name": student.name,
                "grade": student.grade,
                "created_at": student.created_at,
                "word_memory": {
                    word: mem.to_dict() 
                    for word, mem in student.word_memory.items()
                }
            }
            data["students"].append(s_data)
        
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")
    
    def register_student(self, name: str, grade: str) -> Student:
        """注册新学生"""
        student_id = f"stu_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        student = Student(id=student_id, name=name, grade=grade)
        self.students[student_id] = student
        self._save_data()
        return student
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """获取学生"""
        return self.students.get(student_id)
    
    def list_students(self) -> List[Student]:
        """列出所有学生"""
        return list(self.students.values())
    
    def select_word(self, student: Student, 
                   exclude: List[str] = None) -> Optional[Dict]:
        """
        选择下一个要复习的单词
        优先级：到期复习 > 高风险 > 新词
        """
        exclude = exclude or []
        all_words = self.vocab.get_all_words()
        
        now = datetime.now()
        due_words = []      # 到期的
        risk_words = []     # 高风险的
        new_words = []      # 新词
        other_words = []    # 其他
        
        for w_data in all_words:
            word = w_data["word"]
            if word in exclude:
                continue
            
            if word in student.word_memory:
                memory = student.word_memory[word]
                
                # 检查是否到期
                if memory.last_review:
                    last = datetime.fromisoformat(memory.last_review)
                    due_date = last + timedelta(days=memory.interval)
                    if now >= due_date:
                        due_words.append(w_data)
                        continue
                
                # 检查风险
                mc3_result = self.mc3.check(memory)
                if mc3_result["risk_level"] == "high":
                    risk_words.append(w_data)
                else:
                    other_words.append(w_data)
            else:
                new_words.append(w_data)
        
        # 按优先级选择
        if due_words:
            return random.choice(due_words)
        if risk_words:
            return random.choice(risk_words)
        if new_words:
            return random.choice(new_words)
        if other_words:
            return random.choice(other_words)
        
        return None
    
    def generate_question(self, student: Student, 
                         word_data: Dict) -> Dict:
        """生成题目"""
        word = word_data["word"]
        
        # 检查是否有历史错误模式
        if word in student.word_memory:
            memory = student.word_memory[word]
            if memory.primary_error:
                # 根据主要错误类型选择练习
                error = ErrorPattern(memory.primary_error)
                if error == ErrorPattern.SIMILAR_SPELLING:
                    return self.question_gen.generate(word_data, error, "contrast_drill")
                elif error in [ErrorPattern.MISSING_LETTER, 
                              ErrorPattern.EXTRA_LETTER]:
                    return self.question_gen.generate(word_data, error, "spelling_drill")
        
        # 默认生成拼写题
        return self.question_gen.generate(word_data)
    
    def process_answer(self, student_id: str, word: str, 
                      user_answer: str) -> Dict:
        """
        处理用户答案，完整认知流程
        
        Returns:
            完整诊断报告
        """
        student = self.get_student(student_id)
        if not student:
            return {"error": "学生不存在"}
        
        word_data = self.vocab.get_word(word)
        if not word_data:
            return {"error": "单词不存在"}
        
        # 初始化记忆状态
        if word not in student.word_memory:
            student.word_memory[word] = WordMemory(
                word=word, 
                meaning=word_data["meaning"],
                ef=SM2Scheduler.get_initial_ef(None)
            )
        memory = student.word_memory[word]
        
        # ========== S1: 直觉预测 ==========
        s1_result = self.s1.predict(memory)
        
        # ========== 检查答案 ==========
        correct_answer = word
        is_correct = user_answer.lower().strip() == correct_answer.lower().strip()
        
        # ========== S2: 错误分析 ==========
        s2_result = self.s2.analyze(word, user_answer, correct_answer, word_data)
        error_pattern = s2_result["error_pattern"]
        
        # ========== 更新 SM-2 参数 ==========
        quality = SM2Scheduler.quality_from_result(is_correct, error_pattern)
        interval, new_ef, repetitions = SM2Scheduler.calculate_interval(memory, quality)
        
        memory.ef = new_ef
        memory.interval = interval
        memory.repetitions = repetitions
        memory.last_review = datetime.now().isoformat()
        memory.review_count += 1
        if not is_correct:
            memory.error_count += 1
        
        # 记录错误模式
        memory.error_patterns.append("correct" if is_correct else 
                                    (error_pattern.value if error_pattern else "unknown"))
        if error_pattern:
            memory.primary_error = error_pattern.value
        
        # 更新预测准确度
        pred_correct = (s1_result["predicted_recall"] == is_correct)
        memory.prediction_accuracy = (
            memory.prediction_accuracy * 0.7 + (1.0 if pred_correct else 0.0) * 0.3
        )
        
        # ========== MC1: 评估 ==========
        mc1_result = self.mc1.evaluate(s1_result, is_correct, memory)
        
        # ========== MC2: 路由 ==========
        mc2_result = self.mc2.route(mc1_result, s2_result, memory)
        
        # ========== MC3: 监控 ==========
        mc3_result = self.mc3.check(memory)
        
        # 保存数据
        self._save_data()
        
        return {
            "word": word,
            "meaning": word_data["meaning"],
            "user_answer": user_answer,
            "is_correct": is_correct,
            "s1": s1_result,
            "s2": s2_result,
            "sm2": {
                "quality": quality,
                "new_ef": round(new_ef, 2),
                "interval": interval,
                "repetitions": repetitions
            },
            "mc1": mc1_result,
            "mc2": mc2_result,
            "mc3": mc3_result
        }
    
    def print_report(self, report: Dict, verbose: bool = False):
        """打印诊断报告"""
        word = report["word"]
        is_correct = report["is_correct"]
        
        print(f"\n{'='*50}")
        
        # 基本信息
        if is_correct:
            print(f"✅ {word} - 正确")
        else:
            print(f"❌ {word} - 错误")
            print(f"   你的答案: {report['user_answer']}")
        
        # S1
        s1 = report["s1"]
        status_map = {
            "confident": "记得很清楚",
            "hesitant": "有点模糊",
            "blank": "完全没印象"
        }
        print(f"🧠 S1直觉: {status_map.get(s1['status'], s1['status'])} "
              f"(激活度{s1['activation']:.0%})")
        
        # S2
        s2 = report["s2"]
        if s2["error_pattern"]:
            print(f"🔍 错误分析: {s2['analysis']}")
        
        # SM-2
        sm2 = report["sm2"]
        print(f"📊 SM-2: EF={sm2['new_ef']}, 间隔={sm2['interval']}天")
        
        # MC2
        mc2 = report["mc2"]
        print(f"🎯 策略: {mc2['message']}")
        
        # MC3
        mc3 = report["mc3"]
        if mc3["risk_level"] != "low":
            print(f"⚠️  风险: {', '.join(mc3['alerts'])}")
        
        print(f"{'='*50}")
    
    def get_stats(self, student: Student) -> Dict:
        """获取学习统计"""
        return {
            "total_words": student.total_words,
            "mastered": student.mastered_words,
            "weak": len(student.weak_words),
            "weak_list": student.weak_words[:10],
            "avg_ef": sum(m.ef for m in student.word_memory.values()) / 
                     max(len(student.word_memory), 1)
        }


# ==================== 交互界面 ====================

def interactive_mode():
    """交互式学习模式"""
    trainer = SymbiontEnglishTrainer()
    
    print("\n" + "="*60)
    print("🧠 Symbiont 英语单词记忆系统 v3.0")
    print("五层架构 + SM-2 算法 | 认知诊断 + 自适应复习")
    print("="*60)
    
    # 学生选择
    students = trainer.list_students()
    if not students:
        print("\n📋 注册新学生")
        name = input("姓名: ").strip()
        grade = input("年级 (如: 初一): ").strip()
        student = trainer.register_student(name, grade)
        print(f"✅ 欢迎，{student.name}！")
    else:
        print("\n📋 选择学生:")
        for i, s in enumerate(students, 1):
            print(f"   {i}. {s.name} ({s.grade}) - {s.total_words}词")
        print("   0. 注册新学生")
        
        choice = input("\n选择: ").strip()
        if choice == "0":
            name = input("姓名: ").strip()
            grade = input("年级: ").strip()
            student = trainer.register_student(name, grade)
        else:
            student = students[int(choice) - 1]
        print(f"\n✅ 欢迎，{student.name}！")
    
    # 显示统计
    stats = trainer.get_stats(student)
    print(f"\n📊 当前进度: 总词{stats['total_words']} | "
          f"掌握{stats['mastered']} | 薄弱{stats['weak']}")
    
    # 练习循环
    just_wrong = []
    
    while True:
        print("\n" + "-"*60)
        
        # 选择单词
        word_data = trainer.select_word(student, exclude=just_wrong)
        if not word_data:
            word_data = trainer.select_word(student)
        
        if not word_data:
            print("暂无可用单词")
            break
        
        word = word_data["word"]
        just_wrong = []
        
        # 生成题目
        question = trainer.generate_question(student, word_data)
        
        # 显示题目
        print(f"\n📖 [{question['type']}]")
        print(f"   {question['prompt']}")
        if question['type'] == 'spelling':
            print(f"   中文: {question['meaning']}")
        elif question['type'] == 'choice':
            print(f"   意思: {question['meaning']}")
            for i, opt in enumerate(question['options'], 1):
                print(f"      {chr(64+i)}. {opt}")
        elif question['type'] == 'contrast':
            print(f"   句子: {question['sentence']}")
            for i, opt in enumerate(question['options'], 1):
                print(f"      {chr(64+i)}. {opt}")
        elif question['type'] == 'fill_blank':
            print(f"   单词: {question['masked']}")
        
        if question.get('hint'):
            print(f"   💡 提示: {question['hint']}")
        
        # 获取答案
        user_input = input("\n你的答案: ").strip()
        
        if user_input.lower() in ['exit', 'quit', '退出', 'q']:
            break
        
        # 处理答案
        report = trainer.process_answer(student.id, word, user_input)
        trainer.print_report(report)
        
        if not report['is_correct']:
            just_wrong.append(word)
        
        print("\n[按回车继续，Ctrl+C退出]")
        try:
            input()
        except KeyboardInterrupt:
            break
    
    # 结束统计
    print("\n" + "="*60)
    stats = trainer.get_stats(student)
    print("📊 本次结束统计:")
    print(f"   总学习: {stats['total_words']} 词")
    print(f"   已掌握: {stats['mastered']} 词")
    print(f"   需加强: {stats['weak']} 词")
    print(f"   平均EF: {stats['avg_ef']:.2f}")
    print("="*60)
    print("👋 再见！记得按系统建议的时间复习~")


def demo_mode():
    """演示模式"""
    trainer = SymbiontEnglishTrainer()
    
    print("\n" + "="*60)
    print("🎬 Symbiont v3.0 演示模式")
    print("="*60)
    
    # 注册学生
    student = trainer.register_student("小明", "初一")
    print(f"\n[注册学生] {student.name} ({student.grade})")
    
    # 模拟答题
    test_cases = [
        ("necessary", "necessary", "第一次正确"),
        ("necessary", "neccessary", "多写了一个c"),
        ("affect", "effect", "形近词混淆"),
        ("beautiful", "beautifull", "多写了一个l"),
        ("necessary", "neccessary", "再次多写c"),
        ("necessary", "necessary", "纠正后正确"),
    ]
    
    for word, answer, desc in test_cases:
        print(f"\n{'-'*50}")
        print(f"📌 {desc}")
        print(f"   单词: {word}")
        print(f"   答案: {answer}")
        
        report = trainer.process_answer(student.id, word, answer)
        trainer.print_report(report)
    
    # 最终统计
    print(f"\n{'='*60}")
    stats = trainer.get_stats(student)
    print("📊 学习统计:")
    print(f"   总词数: {stats['total_words']}")
    print(f"   掌握: {stats['mastered']}")
    print(f"   薄弱: {stats['weak']}")
    print(f"   薄弱词: {', '.join(stats['weak_list'])}")
    print(f"   平均EF: {stats['avg_ef']:.2f}")
    print("="*60)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_mode()
    else:
        interactive_mode()
