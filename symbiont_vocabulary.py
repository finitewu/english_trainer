#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbiont Vocabulary Trainer v1.0
基于 S1/S2/MC 认知架构的单词记忆系统

S1: 记忆痕迹层 (Memory Trace)
    - 追踪遗忘曲线
    - 记录重复次数
    - 识别错误模式

S2: 遗忘根因分析层 (Forgetting Analysis)
    - 形近词混淆
    - 意思不理解
    - 用法不熟悉
    - 发音问题
    - 缺乏联想

MC: 元认知调度层
    - MC1: 记忆可靠性评估
    - MC2: 复习策略路由
    - MC3: 遗忘预警
"""

import json
import random
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum


class ForgettingType(Enum):
    """遗忘类型分类"""
    SIMILAR_FORM = "形近词混淆"      # affect/effect
    MEANING_VAGUE = "意思模糊"       # 中文对应不准确
    USAGE_UNKNOWN = "用法不熟"       # 不会造句
    PRONUNCIATION = "发音问题"       # 不会读
    SPELLING_PATTERN = "拼写模式"    # 记错字母组合
    NO_ASSOCIATION = "缺乏联想"      # 没有记忆钩子
    UNKNOWN = "未知原因"


@dataclass
class WordMemory:
    """单词记忆状态"""
    word: str
    meaning: str
    last_review: Optional[str] = None      # 上次复习时间
    review_count: int = 0                   # 复习次数
    error_count: int = 0                    # 错误次数
    forgetting_curve: float = 0.0           # 遗忘曲线值 (0-1)
    error_patterns: List[str] = field(default_factory=list)  # 错误模式记录
    forgetting_type: Optional[str] = None   # 遗忘类型
    memory_strength: float = 0.0            # 记忆强度 (0-1)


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
        """已学习的单词总数"""
        return len(self.word_memory)


from vocabularbank import VocabularyBank


class S1UserCognition:
    """
    S1 用户直觉认知层 - 模拟用户的快速直觉反应
    
    当用户看到一个单词时，S1会立即给出一个直觉判断：
    - "记得很清楚" → 能立刻想起拼写/意思
    - "有点印象" → 感觉熟悉但不确定
    - "完全没印象" → 完全想不起来
    
    S1的特点是：快速、基于感觉、可能不准确
    """
    
    def predict_response(self, memory: WordMemory, word_data: Dict) -> Dict:
        """
        模拟用户对单词的直觉反应
        
        返回: {
            "status": "confident" / "hesitant" / "blank",
            "confidence": float,  # S1对自己判断的自信程度
            "predicted_answer": str or None,  # S1预估用户会给出的答案
            "intuition": str,  # 直觉描述
            "activation_level": float  # 记忆激活程度 (0-1)
        }
        """
        word = memory.word
        
        # 计算记忆激活程度（基于复习历史）
        activation = self._calculate_activation(memory)
        
        # 基于激活程度模拟S1反应
        if activation > 0.8:
            # 高激活：用户直觉上"记得很清楚"
            return {
                "status": "confident",
                "confidence": 0.9,
                "predicted_answer": word,  # S1预估用户能答对
                "intuition": "这个词感觉很熟悉，应该能写出来",
                "activation_level": activation
            }
        elif activation > 0.4:
            # 中等激活：用户直觉上"有点印象但不确定"
            # S1可能会预测用户会犯常见错误
            predicted = self._predict_likely_error(word, word_data, memory)
            return {
                "status": "hesitant",
                "confidence": 0.5,
                "predicted_answer": predicted,  # 可能是错的
                "intuition": "好像记得，但不确定对不对...",
                "activation_level": activation
            }
        else:
            # 低激活：用户直觉上"完全没印象"
            return {
                "status": "blank",
                "confidence": 0.1,
                "predicted_answer": None,  # S1预估用户答不出来
                "intuition": "完全想不起来，好像没见过",
                "activation_level": activation
            }
    
    def _calculate_activation(self, memory: WordMemory) -> float:
        """计算记忆激活程度"""
        if memory.review_count == 0:
            return 0.0  # 从未学过
        
        # 基于艾宾浩斯遗忘曲线
        if not memory.last_review:
            return 0.0
        
        last_review = datetime.fromisoformat(memory.last_review)
        hours_passed = (datetime.now() - last_review).total_seconds() / 3600
        
        # 基础遗忘曲线
        base_retention = 0.95 * (0.5 ** (hours_passed / 24))  # 24小时半衰期
        
        # 复习次数增强记忆稳定性
        stability_boost = 1 + (memory.review_count * 0.3)
        retention = min(0.95, base_retention * stability_boost)
        
        # 错误历史降低激活
        error_penalty = memory.error_count * 0.1
        
        return max(0.0, retention - error_penalty)
    
    def _predict_likely_error(self, word: str, word_data: Dict, 
                              memory: WordMemory) -> Optional[str]:
        """
        S1预测用户可能会犯的错误
        基于常见错误模式和历史错误
        """
        # 如果之前有错误模式，预测会重复同样的错误
        if memory.error_patterns:
            last_error = memory.error_patterns[-1]
            if last_error == "correct":
                return word
            elif last_error.startswith("confused_with_"):
                # 预测会再次混淆形近词
                similar = word_data.get("similar", "")
                return similar if similar else word
            elif "spelling" in last_error or "letter" in last_error:
                # 预测会犯拼写错误
                return word_data.get("common_error", word)
        
        # 没有历史时，基于单词特征预测
        if word_data:
            if "similar" in word_data and random.random() < 0.3:
                # 30%概率混淆形近词
                return word_data["similar"]
            if "common_error" in word_data and random.random() < 0.4:
                # 40%概率犯常见拼写错误
                return word_data["common_error"]
        
        return word  # 默认预测答对


class S2ErrorPatternAnalysis:
    """
    S2 错误模式分析层 - 深度分析用户可能的错误原因
    
    当S1判断为"hesitant"或"blank"时，S2启动分析：
    - 为什么用户会不确定？
    - 最可能的错误模式是什么？
    - 需要什么样的提示/干预？
    """
    
    def analyze_potential_errors(self, memory: WordMemory, 
                                  word_data: Dict,
                                  s1_result: Dict) -> Dict:
        """
        分析用户可能的错误模式和原因
        
        返回: {
            "primary_error_type": ForgettingType,
            "secondary_error_types": List[ForgettingType],
            "error_likelihood": Dict[str, float],
            "recommended_hint": str,
            "analysis": str
        }
        """
        word = memory.word
        
        # 基于历史错误模式分析
        error_history = memory.error_patterns
        
        # 统计历史错误类型
        error_counts = {}
        for err in error_history:
            error_counts[err] = error_counts.get(err, 0) + 1
        
        # 分析可能的错误类型及概率
        likelihood = {}
        
        # 1. 形近词混淆概率
        if word_data and "similar" in word_data:
            confused_count = error_counts.get(f"confused_with_{word_data['similar']}", 0)
            likelihood["similar_form"] = min(0.8, 0.3 + confused_count * 0.2)
        else:
            likelihood["similar_form"] = 0.0
        
        # 2. 拼写模式错误概率
        if word_data and "common_error" in word_data:
            spelling_count = error_counts.get("spelling_error", 0) + \
                           error_counts.get("single_letter_error", 0)
            likelihood["spelling_pattern"] = min(0.9, 0.4 + spelling_count * 0.15)
        else:
            likelihood["spelling_pattern"] = 0.3
        
        # 3. 意思模糊概率
        meaning_count = error_counts.get("meaning_vague", 0)
        likelihood["meaning_vague"] = min(0.7, 0.2 + meaning_count * 0.2)
        
        # 4. 缺乏联想概率（新词或很少复习）
        if memory.review_count <= 1:
            likelihood["no_association"] = 0.6
        else:
            likelihood["no_association"] = 0.1
        
        # 确定主要错误类型
        primary_error = max(likelihood, key=likelihood.get)
        primary_type = self._map_to_forgetting_type(primary_error)
        
        # 生成推荐提示
        recommended_hint = self._generate_hint(primary_type, word_data, memory)
        
        return {
            "primary_error_type": primary_type,
            "secondary_error_types": [
                self._map_to_forgetting_type(e) 
                for e, prob in likelihood.items() 
                if prob > 0.3 and e != primary_error
            ],
            "error_likelihood": likelihood,
            "recommended_hint": recommended_hint,
            "analysis": self._generate_analysis(primary_type, likelihood, word_data)
        }
    
    def _map_to_forgetting_type(self, error_key: str) -> ForgettingType:
        """映射错误键到遗忘类型"""
        mapping = {
            "similar_form": ForgettingType.SIMILAR_FORM,
            "spelling_pattern": ForgettingType.SPELLING_PATTERN,
            "meaning_vague": ForgettingType.MEANING_VAGUE,
            "no_association": ForgettingType.NO_ASSOCIATION,
        }
        return mapping.get(error_key, ForgettingType.UNKNOWN)
    
    def _generate_hint(self, error_type: ForgettingType, 
                       word_data: Dict, memory: WordMemory) -> str:
        """根据错误类型生成提示"""
        if not word_data:
            return "仔细回忆这个单词"
        
        hints = {
            ForgettingType.SIMILAR_FORM: 
                f"注意区分：{word_data.get('hint', '和形近词对比记忆')}",
            ForgettingType.SPELLING_PATTERN: 
                f"拼写提示：{word_data.get('hint', '注意字母组合')}",
            ForgettingType.MEANING_VAGUE: 
                f"意思：{word_data['meaning']}",
            ForgettingType.NO_ASSOCIATION: 
                f"联想记忆：{word_data.get('hint', '建立联系帮助记忆')}",
        }
        return hints.get(error_type, "仔细思考")
    
    def _generate_analysis(self, primary_type: ForgettingType,
                          likelihood: Dict, word_data: Dict) -> str:
        """生成分析说明"""
        if primary_type == ForgettingType.SIMILAR_FORM:
            similar = word_data.get("similar", "") if word_data else ""
            return f"用户很可能把 {word_data['word']} 和 {similar} 混淆（概率{likelihood.get('similar_form', 0):.0%}）"
        elif primary_type == ForgettingType.SPELLING_PATTERN:
            return f"用户很可能犯拼写错误（概率{likelihood.get('spelling_pattern', 0):.0%}）"
        elif primary_type == ForgettingType.MEANING_VAGUE:
            return "用户可能对词义记忆模糊"
        else:
            return "用户可能缺乏有效的记忆联结"


class S2ErrorPatternAnalysis:
    """
    S2 错误模式分析层 - 深度分析用户可能的错误原因
    
    当S1判断为"hesitant"或"blank"时，S2启动分析：
    - 为什么用户会不确定？
    - 最可能的错误模式是什么？
    - 需要什么样的提示/干预？
    """
    
    def analyze_potential_errors(self, memory: WordMemory, 
                                  word_data: Dict,
                                  s1_result: Dict) -> Dict:
        """
        分析用户可能的错误模式和原因
        
        返回: {
            "primary_error_type": ForgettingType,
            "secondary_error_types": List[ForgettingType],
            "error_likelihood": Dict[str, float],
            "recommended_hint": str,
            "analysis": str
        }
        """
        word = memory.word
        
        # 基于历史错误模式分析
        error_history = memory.error_patterns
        
        # 统计历史错误类型
        error_counts = {}
        for err in error_history:
            error_counts[err] = error_counts.get(err, 0) + 1
        
        # 分析可能的错误类型及概率
        likelihood = {}
        
        # 1. 形近词混淆概率
        if word_data and "similar" in word_data:
            confused_count = error_counts.get(f"confused_with_{word_data['similar']}", 0)
            likelihood["similar_form"] = min(0.8, 0.3 + confused_count * 0.2)
        else:
            likelihood["similar_form"] = 0.0
        
        # 2. 拼写模式错误概率
        if word_data and "common_error" in word_data:
            spelling_count = error_counts.get("spelling_error", 0) + \
                           error_counts.get("single_letter_error", 0)
            likelihood["spelling_pattern"] = min(0.9, 0.4 + spelling_count * 0.15)
        else:
            likelihood["spelling_pattern"] = 0.3
        
        # 3. 意思模糊概率
        meaning_count = error_counts.get("meaning_vague", 0)
        likelihood["meaning_vague"] = min(0.7, 0.2 + meaning_count * 0.2)
        
        # 4. 缺乏联想概率（新词或很少复习）
        if memory.review_count <= 1:
            likelihood["no_association"] = 0.6
        else:
            likelihood["no_association"] = 0.1
        
        # 确定主要错误类型
        primary_error = max(likelihood, key=likelihood.get)
        primary_type = self._map_to_forgetting_type(primary_error)
        
        # 生成推荐提示
        recommended_hint = self._generate_hint(primary_type, word_data, memory)
        
        return {
            "primary_error_type": primary_type,
            "secondary_error_types": [
                self._map_to_forgetting_type(e) 
                for e, prob in likelihood.items() 
                if prob > 0.3 and e != primary_error
            ],
            "error_likelihood": likelihood,
            "recommended_hint": recommended_hint,
            "analysis": self._generate_analysis(primary_type, likelihood, word_data)
        }
    
    def _map_to_forgetting_type(self, error_key: str) -> ForgettingType:
        """映射错误键到遗忘类型"""
        mapping = {
            "similar_form": ForgettingType.SIMILAR_FORM,
            "spelling_pattern": ForgettingType.SPELLING_PATTERN,
            "meaning_vague": ForgettingType.MEANING_VAGUE,
            "no_association": ForgettingType.NO_ASSOCIATION,
        }
        return mapping.get(error_key, ForgettingType.UNKNOWN)
    
    def _generate_hint(self, error_type: ForgettingType, 
                       word_data: Dict, memory: WordMemory) -> str:
        """根据错误类型生成提示"""
        if not word_data:
            return "仔细回忆这个单词"
        
        hints = {
            ForgettingType.SIMILAR_FORM: 
                f"注意区分：{word_data.get('hint', '和形近词对比记忆')}",
            ForgettingType.SPELLING_PATTERN: 
                f"拼写提示：{word_data.get('hint', '注意字母组合')}",
            ForgettingType.MEANING_VAGUE: 
                f"意思：{word_data['meaning']}",
            ForgettingType.NO_ASSOCIATION: 
                f"联想记忆：{word_data.get('hint', '建立联系帮助记忆')}",
        }
        return hints.get(error_type, "仔细思考")
    
    def _generate_analysis(self, primary_type: ForgettingType,
                          likelihood: Dict, word_data: Dict) -> str:
        """生成分析说明"""
        if primary_type == ForgettingType.SIMILAR_FORM:
            similar = word_data.get("similar", "") if word_data else ""
            return f"用户很可能把 {word_data['word']} 和 {similar} 混淆（概率{likelihood.get('similar_form', 0):.0%}）"
        elif primary_type == ForgettingType.SPELLING_PATTERN:
            return f"用户很可能犯拼写错误（概率{likelihood.get('spelling_pattern', 0):.0%}）"
        elif primary_type == ForgettingType.MEANING_VAGUE:
            return "用户可能对词义记忆模糊"
        else:
            return "用户可能缺乏有效的记忆联结"


class ActualErrorAnalyzer:
    """
    实际错误分析器 - 对比S1/S2预测与实际答案
    用于更新认知模型
    """
    
    def analyze_actual_error(self, memory: WordMemory, 
                            user_answer: str,
                            s1_prediction: Dict,
                            s2_analysis: Dict) -> Dict:
        """
        分析实际错误与预测的对比
        
        返回: {
            "actual_error_type": ForgettingType,
            "matches_prediction": bool,
            "prediction_accuracy": float,
            "learning_insight": str,
            "error_pattern": str
        }
        """
        word = memory.word
        word_data = VocabularyBank.get_word(word)
        
        # 识别实际错误模式
        error_pattern = self._identify_error_pattern(word, user_answer, word_data)
        
        # 映射到遗忘类型
        actual_type = self._map_pattern_to_type(error_pattern, word_data)
        
        # 对比S2预测
        predicted_type = s2_analysis.get("primary_error_type", ForgettingType.UNKNOWN)
        matches = (actual_type == predicted_type)
        
        # 计算预测准确度
        if s1_prediction.get("predicted_answer") == user_answer.lower().strip():
            pred_accuracy = 1.0
        elif s1_prediction.get("status") == "blank" and not user_answer.strip():
            pred_accuracy = 0.8
        else:
            pred_accuracy = 0.0
        
        return {
            "actual_error_type": actual_type,
            "matches_prediction": matches,
            "prediction_accuracy": pred_accuracy,
            "learning_insight": self._generate_insight(matches, actual_type, predicted_type),
            "error_pattern": error_pattern
        }
    
    def _identify_error_pattern(self, word: str, user_answer: str, 
                                 word_data: Optional[Dict]) -> str:
        """识别实际错误模式"""
        if not user_answer or not user_answer.strip():
            return "empty_answer"
        
        user_clean = user_answer.lower().strip()
        word_clean = word.lower().strip()
        
        if user_clean == word_clean:
            return "correct"
        
        # 检查形近词混淆
        if word_data and "similar" in word_data:
            if user_clean == word_data["similar"].lower():
                return f"confused_with_{word_data['similar']}"
        
        # 检查常见错误
        if word_data and "common_error" in word_data:
            if user_clean == word_data["common_error"].lower():
                return "common_spelling_error"
        
        # 检查字母错误
        if len(user_clean) == len(word_clean):
            diff = sum(1 for a, b in zip(user_clean, word_clean) if a != b)
            if diff == 1:
                return "single_letter_error"
            elif diff == 2:
                return "double_letter_error"
        
        if abs(len(user_clean) - len(word_clean)) == 1:
            return "missing_or_extra_letter"
        
        return "general_spelling_error"
    
    def _map_pattern_to_type(self, pattern: str, word_data: Optional[Dict]) -> ForgettingType:
        """映射错误模式到遗忘类型"""
        if pattern == "correct":
            return ForgettingType.UNKNOWN
        elif pattern.startswith("confused_with_"):
            return ForgettingType.SIMILAR_FORM
        elif pattern in ["common_spelling_error", "single_letter_error", 
                        "double_letter_error", "general_spelling_error"]:
            return ForgettingType.SPELLING_PATTERN
        elif pattern == "empty_answer":
            return ForgettingType.NO_ASSOCIATION
        else:
            return ForgettingType.UNKNOWN
    
    def _generate_insight(self, matches: bool, actual: ForgettingType, 
                         predicted: ForgettingType) -> str:
        """生成学习洞察"""
        if matches:
            return f"S2预测准确：用户确实出现了{predicted.value}"
        else:
            return f"S2预测偏差：预测{predicted.value}，实际{actual.value}，需要调整认知模型"


class MC1MemoryConfidence:
    """MC1: 记忆可靠性评估"""
    
    def evaluate(self, s1_result: Dict, s2_result: Dict, 
                 memory: WordMemory) -> Dict:
        """评估记忆可靠性（旧版兼容）"""
        
        # 因素1: S1记忆强度 (40%)
        s1_score = s1_result.get("confidence", 0.5) * 0.4
        
        # 因素2: S2根因确定性 (30%) - 答对时可能没有s2_result
        s2_score = s2_result.get("confidence", 0.5) * 0.3 if s2_result else 0.15
        
        # 因素3: 复习次数稳定性 (20%)
        review_score = min(memory.review_count / 5, 1.0) * 0.2
        
        # 因素4: 最近表现 (10%)
        recent_errors = len([e for e in memory.error_patterns[-5:] if e != "correct"])
        recent_score = (1 - recent_errors / 5) * 0.1
        
        overall = s1_score + s2_score + review_score + recent_score
        
        return {
            "overall_confidence": round(overall, 2),
            "s1_contribution": round(s1_score, 2),
            "s2_contribution": round(s2_score, 2),
            "review_contribution": round(review_score, 2),
            "recent_contribution": round(recent_score, 2)
        }
    
    def evaluate_with_prediction(self, s1_prediction: Dict, 
                                  actual_analysis: Dict,
                                  memory: WordMemory) -> Dict:
        """
        基于S1预测准确度评估记忆可靠性（新版）
        
        如果S1预测准确，说明系统对用户认知建模较好
        如果S1预测偏差大，说明需要调整认知模型
        """
        # 因素1: S1预测准确度 (40%)
        pred_accuracy = actual_analysis.get("prediction_accuracy", 0.5)
        s1_score = pred_accuracy * 0.4
        
        # 因素2: S2预测匹配度 (30%)
        matches_prediction = actual_analysis.get("matches_prediction", False)
        s2_score = 0.3 if matches_prediction else 0.1
        
        # 因素3: 记忆激活程度 (20%)
        activation = s1_prediction.get("activation_level", 0.5)
        activation_score = activation * 0.2
        
        # 因素4: 最近表现 (10%)
        recent_errors = len([e for e in memory.error_patterns[-5:] if e != "correct"])
        recent_score = (1 - recent_errors / 5) * 0.1
        
        overall = s1_score + s2_score + activation_score + recent_score
        
        return {
            "overall_confidence": round(overall, 2),
            "s1_prediction_accuracy": round(pred_accuracy, 2),
            "s2_match": matches_prediction,
            "activation_level": round(activation, 2),
            "recent_score": round(recent_score, 2)
        }


class MC2ReviewRouter:
    """MC2: 复习策略路由"""
    
    def route(self, mc1_result: Dict, s2_result: Dict) -> Dict:
        """决定复习策略"""
        confidence = mc1_result["overall_confidence"]
        forgetting_type = s2_result["type"]
        
        # 高置信度 → 快速复习
        if confidence > 0.7:
            return {
                "strategy": "quick_review",
                "action": "快速过一遍，延长复习间隔",
                "next_review_days": 7
            }
        
        # 中等置信度 → 针对性复习
        if confidence > 0.4:
            if forgetting_type == ForgettingType.SIMILAR_FORM:
                return {
                    "strategy": "contrast_review",
                    "action": "对比记忆：把形近词放在一起看",
                    "next_review_days": 3
                }
            elif forgetting_type == ForgettingType.SPELLING_PATTERN:
                return {
                    "strategy": "pattern_drill",
                    "action": "拼写模式专项练习",
                    "next_review_days": 2
                }
            else:
                return {
                    "strategy": "standard_review",
                    "action": "标准复习流程",
                    "next_review_days": 3
                }
        
        # 低置信度 → 重新学习
        return {
            "strategy": "relearn",
            "action": "重新学习，建立新的记忆联结",
            "next_review_days": 1
        }


class MC3ForgettingAlert:
    """MC3: 遗忘预警"""
    
    def check(self, student: Student, memory: WordMemory, 
              mc1_result: Dict) -> Dict:
        """检查是否需要预警"""
        risks = []
        risk_score = 0.0
        
        # 风险1: 连续多次错误
        recent_errors = len([e for e in memory.error_patterns[-5:] if e != "correct"])
        if recent_errors >= 3:
            risks.append(f"连续{recent_errors}次错误")
            risk_score += 0.3
        
        # 风险2: 记忆强度极低
        if memory.memory_strength < 0.3:
            risks.append("记忆几乎完全遗忘")
            risk_score += 0.3
        
        # 风险3: 系统置信度低
        if mc1_result["overall_confidence"] < 0.3:
            risks.append("系统无法判断记忆状态")
            risk_score += 0.2
        
        # 风险4: 复习很多次还是错
        if memory.review_count >= 5 and memory.error_count / max(memory.review_count, 1) > 0.5:
            risks.append("多次复习仍掌握不佳")
            risk_score += 0.2
        
        return {
            "risk_score": min(risk_score, 1.0),
            "needs_attention": risk_score > 0.5,
            "risks": risks
        }


class QuestionType(Enum):
    """题目类型"""
    SPELLING = "拼写题"           # 看中文写英文
    CHOICE = "选择题"             # 看英文选中文/看中文选英文
    FILL_BLANK = "填空题"         # 句子填空
    MATCHING = "连线题"           # 词义匹配
    LISTENING = "听写题"          # 听写（模拟）
    SENTENCE = "造句题"           # 用单词造句
    ANTONYM = "反义词"            # 反义词选择
    COLLOCATION = "搭配题"        # 固定搭配


@dataclass
class QuestionBankItem:
    """题库条目"""
    word: str
    question_type: str
    question: Dict
    difficulty: float = 0.5
    usage_count: int = 0
    correct_count: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    @property
    def accuracy(self) -> float:
        """正确率"""
        if self.usage_count == 0:
            return 0.5
        return self.correct_count / self.usage_count


class LLMQuestionBank:
    """
    LLM 智能题库系统
    - 为未掌握单词生成高质量题目
    - 本地存储，持续积累
    - 根据学生表现优化题目选择
    """
    
    def __init__(self, bank_file: str = "llm_question_bank.json"):
        self.bank_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            bank_file
        )
        self.questions: Dict[str, List[QuestionBankItem]] = {}  # word -> questions
        self._load_bank()
    
    def _load_bank(self):
        """加载题库"""
        if os.path.exists(self.bank_file):
            try:
                with open(self.bank_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for word, items in data.get("questions", {}).items():
                        self.questions[word] = [
                            QuestionBankItem(**item) for item in items
                        ]
            except Exception as e:
                print(f"加载题库失败: {e}")
    
    def _save_bank(self):
        """保存题库"""
        try:
            data = {
                "questions": {}
            }
            for word, items in self.questions.items():
                data["questions"][word] = [
                    {
                        "word": item.word,
                        "question_type": item.question_type,
                        "question": item.question,
                        "difficulty": item.difficulty,
                        "usage_count": item.usage_count,
                        "correct_count": item.correct_count,
                        "created_at": item.created_at
                    }
                    for item in items
                ]
            with open(self.bank_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存题库失败: {e}")
    
    def has_questions(self, word: str, min_count: int = 1) -> bool:
        """检查是否有该单词的题目"""
        return word in self.questions and len(self.questions[word]) >= min_count
    
    def get_question(self, word: str, 
                     exclude_types: List[str] = None) -> Optional[Dict]:
        """
        获取一个题目
        优先选择：正确率适中、使用次数少的题目
        """
        if word not in self.questions or not self.questions[word]:
            return None
        
        exclude_types = exclude_types or []
        available = [q for q in self.questions[word] 
                    if q.question_type not in exclude_types]
        
        if not available:
            available = self.questions[word]
        
        # 排序：优先选择使用次数少、正确率适中的题目
        # 分数 = 正确率接近0.5 + 使用次数少
        def score(item: QuestionBankItem):
            accuracy_score = 1 - abs(item.accuracy - 0.5) * 2  # 0.5最佳，偏离减分
            usage_score = 1 / (1 + item.usage_count * 0.1)  # 使用次数越少越好
            return accuracy_score + usage_score
        
        available.sort(key=score, reverse=True)
        selected = available[0]
        
        # 更新使用次数
        selected.usage_count += 1
        self._save_bank()
        
        return {
            "type": selected.question_type,
            **selected.question
        }
    
    def update_result(self, word: str, question_type: str, is_correct: bool):
        """更新题目使用结果"""
        if word not in self.questions:
            return
        
        for item in self.questions[word]:
            if item.question_type == question_type:
                if is_correct:
                    item.correct_count += 1
                self._save_bank()
                break
    
    def add_questions(self, word: str, questions: List[Dict]):
        """批量添加题目到题库"""
        if word not in self.questions:
            self.questions[word] = []
        
        for q in questions:
            item = QuestionBankItem(
                word=word,
                question_type=q.get("type", "选择题"),
                question=q,
                difficulty=q.get("difficulty", 0.5)
            )
            self.questions[word].append(item)
        
        self._save_bank()
    
    def get_stats(self, word: str = None) -> Dict:
        """获取题库统计"""
        if word:
            if word not in self.questions:
                return {"word": word, "count": 0}
            items = self.questions[word]
            return {
                "word": word,
                "count": len(items),
                "avg_accuracy": sum(i.accuracy for i in items) / len(items),
                "total_usage": sum(i.usage_count for i in items)
            }
        
        # 全局统计
        total_words = len(self.questions)
        total_questions = sum(len(items) for items in self.questions.values())
        return {
            "total_words": total_words,
            "total_questions": total_questions,
            "avg_questions_per_word": total_questions / total_words if total_words > 0 else 0
        }


class LLMQuestionGenerator:
    """
    LLM 智能题目生成器
    调用LLM为未掌握单词生成高质量题目
    """
    
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        self.api_base = os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1")
    
    def generate_questions(self, word: str, meaning: str, 
                          forgetting_type: ForgettingType,
                          count: int = 3) -> List[Dict]:
        """
        为单词生成题目
        如果LLM不可用，使用高级模板生成
        """
        # 根据遗忘类型生成针对性的题目
        generators = {
            ForgettingType.SPELLING_PATTERN: self._generate_spelling_questions,
            ForgettingType.SIMILAR_FORM: self._generate_similar_form_questions,
            ForgettingType.MEANING_VAGUE: self._generate_meaning_questions,
            ForgettingType.USAGE_UNKNOWN: self._generate_usage_questions,
            ForgettingType.PRONUNCIATION: self._generate_pronunciation_questions,
            ForgettingType.NO_ASSOCIATION: self._generate_association_questions,
            ForgettingType.UNKNOWN: self._generate_general_questions,
        }
        
        generator = generators.get(forgetting_type, self._generate_general_questions)
        return generator(word, meaning, count)
    
    def _generate_spelling_questions(self, word: str, meaning: str, 
                                     count: int) -> List[Dict]:
        """针对拼写错误的题目"""
        questions = []
        
        # 题目1: 填空关键字母
        masked = self._mask_difficult_part(word)
        questions.append({
            "type": "填空题",
            "prompt": f"补全单词 ({meaning})",
            "question": f"{masked}",
            "answer": word,
            "check_type": "exact",
            "helper_text": "注意容易拼错的字母",
            "difficulty": 0.7,
            "focus": "spelling"
        })
        
        # 题目2: 选择正确拼写
        distractors = self._generate_spelling_distractors(word)
        options = [word] + distractors[:3]
        random.shuffle(options)
        questions.append({
            "type": "选择题",
            "prompt": f"选择正确的拼写 ({meaning})",
            "options": options,
            "answer": word,
            "check_type": "choice",
            "helper_text": "仔细看每个字母",
            "difficulty": 0.6,
            "focus": "spelling"
        })
        
        # 题目3: 字母排序
        letters = list(word)
        random.shuffle(letters)
        questions.append({
            "type": "排序题",
            "prompt": f"将字母重新排序组成单词 ({meaning})",
            "letters": letters,
            "answer": word,
            "check_type": "exact",
            "helper_text": f"提示: 共{len(word)}个字母",
            "difficulty": 0.5,
            "focus": "spelling"
        })
        
        return questions[:count]
    
    def _generate_similar_form_questions(self, word: str, meaning: str, 
                                         count: int) -> List[Dict]:
        """针对形近词混淆的题目"""
        questions = []
        
        # 获取形近词
        word_data = VocabularyBank.get_word(word)
        similar = word_data.get("similar", "") if word_data else ""
        similar_meaning = ""
        if similar:
            similar_data = VocabularyBank.get_word(similar)
            if similar_data:
                similar_meaning = similar_data["meaning"]
        
        if similar and similar_meaning:
            # 题目1: 对比选择
            questions.append({
                "type": "选择题",
                "prompt": f"选择正确的单词填空",
                "sentence": f"The weather will _____ our plans. (影响)",
                "options": [word, similar, "accept", "except"],
                "answer": word,
                "check_type": "choice",
                "helper_text": f"{word}: {meaning} vs {similar}: {similar_meaning}",
                "difficulty": 0.7,
                "focus": "similar_form"
            })
            
            # 题目2: 词义辨析
            questions.append({
                "type": "连线题",
                "prompt": f"将单词与正确意思连线",
                "pairs": [
                    {"word": word, "meaning": meaning},
                    {"word": similar, "meaning": similar_meaning},
                    {"word": "accept", "meaning": "v. 接受"},
                    {"word": "except", "meaning": "prep. 除了"}
                ],
                "target_word": word,
                "answer": meaning,
                "check_type": "matching",
                "helper_text": f"注意区分 {word} 和 {similar}",
                "difficulty": 0.6,
                "focus": "similar_form"
            })
            
            # 题目3: 造句区分
            questions.append({
                "type": "造句题",
                "prompt": f"用 '{word}' ({meaning}) 和 '{similar}' ({similar_meaning}) 各造一个句子",
                "word": word,
                "similar": similar,
                "check_type": "subjective",
                "helper_text": f"注意两个词的用法区别",
                "difficulty": 0.8,
                "focus": "similar_form"
            })
        
        return questions[:count]
    
    def _generate_meaning_questions(self, word: str, meaning: str, 
                                    count: int) -> List[Dict]:
        """针对意思模糊的题目"""
        questions = []
        
        # 题目1: 语境选择
        questions.append({
            "type": "选择题",
            "prompt": f"选择 '{word}' 在句子中的正确意思",
            "sentence": f"This is a {word} moment for us.",
            "options": [meaning.replace("adj. ", "").replace("n. ", ""), 
                       "错误的", "简单的", "困难的"],
            "answer": meaning.replace("adj. ", "").replace("n. ", ""),
            "check_type": "choice",
            "helper_text": f"{word} = {meaning}",
            "difficulty": 0.6,
            "focus": "meaning"
        })
        
        # 题目2: 词义匹配
        all_words = VocabularyBank.get_all_words()
        other_words = random.sample([w for w in all_words if w["word"] != word], 3)
        pairs = [{"word": word, "meaning": meaning}]
        for w in other_words:
            pairs.append({"word": w["word"], "meaning": w["meaning"]})
        random.shuffle(pairs)
        
        questions.append({
            "type": "连线题",
            "prompt": f"将单词与意思连线",
            "pairs": pairs,
            "target_word": word,
            "answer": meaning,
            "check_type": "matching",
            "helper_text": f"找出 '{word}' 的意思",
            "difficulty": 0.5,
            "focus": "meaning"
        })
        
        return questions[:count]
    
    def _generate_usage_questions(self, word: str, meaning: str, 
                                  count: int) -> List[Dict]:
        """针对用法不熟的题目"""
        questions = []
        
        # 题目1: 搭配选择
        questions.append({
            "type": "选择题",
            "prompt": f"选择 '{word}' 的正确搭配",
            "options": [f"very {word}", f"{word} at", f"{word} with", f"{word} about"],
            "answer": f"very {word}",
            "check_type": "choice",
            "helper_text": f"{word} 是形容词，常用 very 修饰",
            "difficulty": 0.6,
            "focus": "usage"
        })
        
        # 题目2: 句子填空
        questions.append({
            "type": "填空题",
            "prompt": f"用 '{word}' 的适当形式填空",
            "sentence": f"It is _____ to practice every day.",
            "answer": word,
            "check_type": "exact",
            "helper_text": f"{word} = {meaning}",
            "difficulty": 0.7,
            "focus": "usage"
        })
        
        return questions[:count]
    
    def _generate_pronunciation_questions(self, word: str, meaning: str, 
                                          count: int) -> List[Dict]:
        """针对发音问题的题目"""
        questions = []
        
        # 音标提示拼写
        phonetic_hints = {
            "necessary": "/'nesəsəri/",
            "beautiful": "/'bju:tiful/",
            "environment": "/in'vairənmənt/",
        }
        phonetic = phonetic_hints.get(word.lower(), "")
        
        if phonetic:
            questions.append({
                "type": "听写题",
                "prompt": f"根据音标拼写单词",
                "phonetic": phonetic,
                "meaning": meaning,
                "answer": word,
                "check_type": "exact",
                "helper_text": "注意重音位置",
                "difficulty": 0.7,
                "focus": "pronunciation"
            })
        
        return questions[:count]
    
    def _generate_association_questions(self, word: str, meaning: str, 
                                        count: int) -> List[Dict]:
        """针对缺乏联想的题目"""
        questions = []
        
        # 联想记忆题
        questions.append({
            "type": "联想题",
            "prompt": f"用联想记忆法记住 '{word}'",
            "word": word,
            "meaning": meaning,
            "hint": f"想象一个场景帮助你记住 {word}",
            "check_type": "subjective",
            "helper_text": f"{word} = {meaning}，创造一个画面",
            "difficulty": 0.5,
            "focus": "association"
        })
        
        return questions[:count]
    
    def _generate_general_questions(self, word: str, meaning: str, 
                                    count: int) -> List[Dict]:
        """通用题目"""
        questions = []
        
        # 拼写题
        questions.append({
            "type": "拼写题",
            "prompt": f"请拼写单词",
            "hint": f"中文意思: {meaning}",
            "answer": word,
            "check_type": "exact",
            "helper_text": "",
            "difficulty": 0.5,
            "focus": "general"
        })
        
        # 选择题
        all_words = VocabularyBank.get_all_words()
        distractors = random.sample([w["word"] for w in all_words if w["word"] != word], 3)
        options = [word] + distractors
        random.shuffle(options)
        
        questions.append({
            "type": "选择题",
            "prompt": f"选择正确的英文单词",
            "meaning": meaning,
            "options": options,
            "answer": word,
            "check_type": "choice",
            "helper_text": f"意思: {meaning}",
            "difficulty": 0.5,
            "focus": "general"
        })
        
        return questions[:count]
    
    def _mask_difficult_part(self, word: str) -> str:
        """遮盖单词的难点部分"""
        # 识别常见难点：双写字母、不发音字母等
        difficult_patterns = ["cc", "ss", "rr", "ll", "gh", "ough", "tion", "sion"]
        
        masked = word
        for pattern in difficult_patterns:
            if pattern in word.lower():
                masked = masked.replace(pattern, "_" * len(pattern), 1)
                return masked
        
        # 默认遮盖中间部分
        if len(word) > 4:
            return word[:2] + "_" * (len(word) - 4) + word[-2:]
        return word[0] + "_" * (len(word) - 2) + word[-1]
    
    def _generate_spelling_distractors(self, word: str) -> List[str]:
        """生成拼写干扰项"""
        distractors = []
        
        # 常见拼写错误模式
        if "cc" in word:
            distractors.append(word.replace("cc", "c"))
        if "ss" in word:
            distractors.append(word.replace("ss", "s"))
        if "rr" in word:
            distractors.append(word.replace("rr", "r"))
        
        # 元音替换
        vowels = "aeiou"
        for v in vowels:
            if v in word:
                for rv in vowels:
                    if rv != v:
                        distractors.append(word.replace(v, rv, 1))
                        break
                break
        
        return distractors


class QuestionGenerator:
    """
    题目生成器 - 生成多样化的练习题
    整合本地模板生成和LLM题库
    """
    
    def __init__(self, llm_bank: LLMQuestionBank = None):
        self.used_questions = []  # 记录最近用过的题型，避免重复
        self.llm_bank = llm_bank or LLMQuestionBank()
        self.llm_generator = LLMQuestionGenerator()
    
    def generate_question(self, word_data: Dict, 
                          student: Student = None,
                          question_type: QuestionType = None,
                          use_llm_bank: bool = True) -> Dict:
        """
        生成一道练习题
        
        Args:
            word_data: 单词数据
            student: 学生对象（用于个性化）
            question_type: 指定题型，None则自动选择
            use_llm_bank: 是否优先使用LLM题库
        """
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 如果使用LLM题库且该单词有题库
        if use_llm_bank and self.llm_bank.has_questions(word):
            # 获取最近用过的题型，避免重复
            exclude_types = [t.value for t in self.used_questions]
            llm_question = self.llm_bank.get_question(word, exclude_types)
            if llm_question:
                # 记录题型使用
                q_type = llm_question.get("type", "选择题")
                for qt in QuestionType:
                    if qt.value == q_type:
                        self.used_questions.append(qt)
                        if len(self.used_questions) > 3:
                            self.used_questions.pop(0)
                        break
                return llm_question
        
        # 如果没有指定题型，智能选择
        if question_type is None:
            question_type = self._select_question_type(word_data, student)
        """
        生成一道练习题
        
        Args:
            word_data: 单词数据
            student: 学生对象（用于个性化）
            question_type: 指定题型，None则自动选择
        """
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 如果没有指定题型，智能选择
        if question_type is None:
            question_type = self._select_question_type(word_data, student)
        
        # 根据题型生成题目
        generators = {
            QuestionType.SPELLING: self._generate_spelling,
            QuestionType.CHOICE: self._generate_choice,
            QuestionType.FILL_BLANK: self._generate_fill_blank,
            QuestionType.MATCHING: self._generate_matching,
            QuestionType.LISTENING: self._generate_listening,
            QuestionType.SENTENCE: self._generate_sentence,
            QuestionType.ANTONYM: self._generate_antonym,
            QuestionType.COLLOCATION: self._generate_collocation,
        }
        
        generator = generators.get(question_type, self._generate_spelling)
        question = generator(word_data, student)
        question["type"] = question_type.value
        
        # 记录题型使用
        self.used_questions.append(question_type)
        if len(self.used_questions) > 3:
            self.used_questions.pop(0)
        
        return question
    
    def _select_question_type(self, word_data: Dict, 
                              student: Student = None) -> QuestionType:
        """智能选择题型 - 避免连续重复"""
        word = word_data["word"]
        
        # 根据单词特点选择适合的题型
        available_types = [QuestionType.SPELLING, QuestionType.CHOICE, 
                          QuestionType.FILL_BLANK]
        
        # 高频词增加造句和搭配
        if word_data.get("category") == "high_frequency":
            available_types.extend([QuestionType.SENTENCE, QuestionType.COLLOCATION])
        
        # 形近词增加反义词辨析
        if "similar" in word_data:
            available_types.extend([QuestionType.MATCHING, QuestionType.ANTONYM])
        
        # 排除最近用过的题型
        available_types = [t for t in available_types 
                          if t not in self.used_questions]
        
        # 如果都排除了，重置
        if not available_types:
            available_types = list(QuestionType)
        
        return random.choice(available_types)
    
    def _generate_spelling(self, word_data: Dict, 
                           student: Student = None) -> Dict:
        """拼写题：看中文写英文"""
        return {
            "prompt": f"请拼写单词",
            "word": word_data["word"],
            "meaning": word_data["meaning"],
            "hint": f"中文意思: {word_data['meaning']}",
            "answer": word_data["word"],
            "check_type": "exact",
            "helper_text": word_data.get("hint", ""),
        }
    
    def _generate_choice(self, word_data: Dict, 
                         student: Student = None) -> Dict:
        """选择题：看英文选中文 或 看中文选英文"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 随机决定是英选中还是中选英
        if random.choice([True, False]):
            # 看英文选中文
            # 生成干扰项
            distractors = self._generate_meaning_distractors(word_data)
            options = [meaning] + distractors
            random.shuffle(options)
            
            return {
                "prompt": f"选择正确的中文意思",
                "word": word,
                "options": options,
                "answer": meaning,
                "check_type": "choice",
                "helper_text": f"Word: {word}",
            }
        else:
            # 看中文选英文
            distractors = self._generate_word_distractors(word_data)
            options = [word] + distractors
            random.shuffle(options)
            
            return {
                "prompt": f"选择正确的英文单词",
                "meaning": meaning,
                "options": options,
                "answer": word,
                "check_type": "choice",
                "helper_text": f"意思: {meaning}",
            }
    
    def _generate_fill_blank(self, word_data: Dict, 
                             student: Student = None) -> Dict:
        """填空题：句子填空"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 简单的句子模板
        templates = [
            "I think this is very _____ .",
            "She has a _____ smile.",
            "It's _____ to learn English well.",
            "The _____ was very important.",
            "We need to _____ our plan.",
        ]
        
        # 根据词性选择模板（简化版）
        sentence = random.choice(templates)
        
        # 生成带空格的句子
        blank_sentence = sentence.replace("_____", "______")
        
        return {
            "prompt": f"用单词填空 ({meaning})",
            "sentence": blank_sentence,
            "answer": word,
            "check_type": "exact",
            "helper_text": word_data.get("hint", ""),
            "full_sentence": sentence.replace("_____", word),
        }
    
    def _generate_matching(self, word_data: Dict, 
                           student: Student = None) -> Dict:
        """连线题/匹配题：词义匹配"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 获取其他单词作为干扰
        all_words = VocabularyBank.get_all_words()
        other_words = [w for w in all_words if w["word"] != word]
        distractors = random.sample(other_words, min(3, len(other_words)))
        
        pairs = [{"word": word, "meaning": meaning}]
        for d in distractors:
            pairs.append({"word": d["word"], "meaning": d["meaning"]})
        
        random.shuffle(pairs)
        
        return {
            "prompt": f"将单词与正确意思连线",
            "pairs": pairs,
            "target_word": word,
            "answer": meaning,
            "check_type": "matching",
            "helper_text": f"找出 '{word}' 的意思",
        }
    
    def _generate_listening(self, word_data: Dict, 
                            student: Student = None) -> Dict:
        """听写题（模拟）：给出音标/发音提示"""
        word = word_data["word"]
        
        # 简单的音标提示（模拟）
        phonetic_hints = {
            "necessary": "/'nesəsəri/",
            "beautiful": "/'bju:tiful/",
            "environment": "/in'vairənmənt/",
            "government": "/'gʌvənmənt/",
            "pronunciation": "/prəu,nʌnsi'eiʃən/",
        }
        
        phonetic = phonetic_hints.get(word.lower(), "[根据发音拼写]")
        
        return {
            "prompt": f"根据音标拼写单词",
            "phonetic": phonetic,
            "meaning": word_data["meaning"],
            "answer": word,
            "check_type": "exact",
            "helper_text": word_data.get("hint", ""),
        }
    
    def _generate_sentence(self, word_data: Dict, 
                           student: Student = None) -> Dict:
        """造句题：用单词造句"""
        word = word_data["word"]
        meaning = word_data["meaning"]
        
        # 提供例句作为参考
        example_templates = {
            "beautiful": "The sunset is beautiful.",
            "necessary": "It's necessary to practice every day.",
            "important": "This is very important for us.",
            "different": "We have different ideas.",
        }
        
        example = example_templates.get(word.lower(), f"Try to use '{word}' in a sentence.")
        
        return {
            "prompt": f"用 '{word}' ({meaning}) 造一个句子",
            "word": word,
            "meaning": meaning,
            "example": example,
            "check_type": "subjective",  # 主观题，需要人工判断或简单检查
            "helper_text": "参考例句: " + example,
        }
    
    def _generate_antonym(self, word_data: Dict, 
                          student: Student = None) -> Dict:
        """反义词题"""
        word = word_data["word"]
        
        # 简单的反义词映射
        antonyms = {
            "beautiful": "ugly",
            "different": "same",
            "important": "unimportant",
            "necessary": "unnecessary",
            "successful": "unsuccessful",
        }
        
        antonym = antonyms.get(word.lower())
        
        if antonym:
            distractors = ["happy", "sad", "big", "small"]
            options = [antonym] + random.sample(distractors, 3)
            random.shuffle(options)
            
            return {
                "prompt": f"选择 '{word}' 的反义词",
                "word": word,
                "meaning": word_data["meaning"],
                "options": options,
                "answer": antonym,
                "check_type": "choice",
                "helper_text": f"{word} 的意思是 {word_data['meaning']}",
            }
        else:
            # 如果没有反义词，回退到选择题
            return self._generate_choice(word_data, student)
    
    def _generate_collocation(self, word_data: Dict, 
                              student: Student = None) -> Dict:
        """搭配题：固定搭配"""
        word = word_data["word"]
        
        # 常见搭配
        collocations = {
            "beautiful": ["beautiful girl", "beautiful day", "beautiful voice"],
            "important": ["very important", "important decision", "important for"],
            "different": ["different from", "very different", "completely different"],
            "necessary": ["necessary to", "absolutely necessary", "if necessary"],
            "experience": ["work experience", "rich experience", "gain experience"],
        }
        
        word_collocations = collocations.get(word.lower())
        
        if word_collocations:
            correct = random.choice(word_collocations)
            # 生成干扰搭配
            wrong_options = [
                f"{word} at", f"{word} with", f"{word} about",
                f"very {word}", f"more {word}",
            ]
            wrong = random.choice(wrong_options)
            
            options = [correct, wrong, f"{word} of", f"{word} in"]
            random.shuffle(options)
            
            return {
                "prompt": f"选择 '{word}' 的正确搭配",
                "word": word,
                "meaning": word_data["meaning"],
                "options": options,
                "answer": correct,
                "check_type": "choice",
                "helper_text": "想想这个词常用在什么短语里",
            }
        else:
            return self._generate_choice(word_data, student)
    
    def _generate_word_distractors(self, word_data: Dict) -> List[str]:
        """生成单词干扰项"""
        word = word_data["word"]
        distractors = []
        
        # 优先使用形近词
        if "similar" in word_data:
            distractors.append(word_data["similar"])
        
        # 从词库中随机选择
        all_words = VocabularyBank.get_all_words()
        other_words = [w["word"] for w in all_words 
                      if w["word"] != word and w["word"] not in distractors]
        
        needed = 3 - len(distractors)
        if other_words and needed > 0:
            distractors.extend(random.sample(other_words, min(needed, len(other_words))))
        
        return distractors
    
    def _generate_meaning_distractors(self, word_data: Dict) -> List[str]:
        """生成中文意思干扰项"""
        all_words = VocabularyBank.get_all_words()
        other_meanings = [w["meaning"] for w in all_words 
                         if w["word"] != word_data["word"]]
        
        return random.sample(other_meanings, min(3, len(other_meanings)))


class LLMPracticeGenerator:
    """
    LLM 练习题生成器
    根据 S2 分析的错误类型，生成针对性练习题
    """
    
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        self.api_base = os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1")
    
    def generate_exercise(self, word: str, meaning: str, 
                          forgetting_type: ForgettingType,
                          error_analysis: str) -> Dict:
        """
        生成针对性练习题
        如果LLM不可用，使用本地模板生成
        """
        # 根据错误类型选择练习模板
        if forgetting_type == ForgettingType.SPELLING_PATTERN:
            return self._spelling_pattern_exercise(word, meaning, error_analysis)
        elif forgetting_type == ForgettingType.SIMILAR_FORM:
            return self._similar_form_exercise(word, meaning, error_analysis)
        elif forgetting_type == ForgettingType.MEANING_VAGUE:
            return self._meaning_exercise(word, meaning)
        elif forgetting_type == ForgettingType.USAGE_UNKNOWN:
            return self._usage_exercise(word, meaning)
        else:
            return self._general_exercise(word, meaning)
    
    def _spelling_pattern_exercise(self, word: str, meaning: str, 
                                    error_analysis: str) -> Dict:
        """拼写模式专项练习"""
        # 提取关键字母模式
        exercises = []
        
        # 练习1: 填空关键字母
        masked = self._mask_critical_letters(word)
        exercises.append({
            "type": "填空",
            "question": f"补全单词: {masked}",
            "answer": word,
            "hint": "注意容易写错的字母"
        })
        
        # 练习2: 选择正确拼写
        distractors = self._generate_distractors(word)
        options = [word] + distractors
        random.shuffle(options)
        exercises.append({
            "type": "选择",
            "question": f"选择正确的拼写 ({meaning}):",
            "options": options,
            "answer": word,
            "hint": "想想记忆口诀"
        })
        
        # 练习3: 音节拆分
        syllables = self._split_syllables(word)
        exercises.append({
            "type": "拆分",
            "question": f"按音节拆分: {word}",
            "answer": syllables,
            "hint": f"正确答案是: {syllables}"
        })
        
        return {
            "focus": "拼写模式",
            "exercises": exercises,
            "tip": error_analysis
        }
    
    def _similar_form_exercise(self, word: str, meaning: str,
                                error_analysis: str) -> Dict:
        """形近词对比练习"""
        word_data = VocabularyBank.get_word(word)
        similar = word_data.get("similar", "") if word_data else ""
        
        exercises = []
        
        # 练习1: 对比填空
        exercises.append({
            "type": "对比填空",
            "question": f"用 {word} 或 {similar} 填空:",
            "sentences": [
                f"The weather will _____ our plans. (影响)",
                f"The _____ of the medicine was immediate. (效果)"
            ],
            "answers": [word, similar],
            "hint": f"{word}: 动词(动作); {similar}: 名词(结果)"
        })
        
        # 练习2: 词义选择
        exercises.append({
            "type": "词义辨析",
            "question": f"'{word}' 和 '{similar}' 的区别是?",
            "options": [
                f"{word}是动词，{similar}是名词",
                f"{word}是名词，{similar}是动词",
                "两者意思相同",
                "两者发音相同"
            ],
            "answer": f"{word}是动词，{similar}是名词",
            "hint": "看词性区别"
        })
        
        return {
            "focus": "形近词辨析",
            "exercises": exercises,
            "tip": error_analysis
        }
    
    def _meaning_exercise(self, word: str, meaning: str) -> Dict:
        """词义理解练习"""
        return {
            "focus": "词义理解",
            "exercises": [{
                "type": "造句",
                "question": f"用 '{word}' ({meaning}) 造一个句子:",
                "hint": "想想这个词在什么场景用"
            }],
            "tip": f"记住: {word} = {meaning}"
        }
    
    def _usage_exercise(self, word: str, meaning: str) -> Dict:
        """用法练习"""
        return {
            "focus": "用法掌握",
            "exercises": [{
                "type": "搭配",
                "question": f"'{word}' 常和哪些词搭配?",
                "hint": "想想常见短语"
            }],
            "tip": "注意词性和搭配"
        }
    
    def _general_exercise(self, word: str, meaning: str) -> Dict:
        """通用练习"""
        return {
            "focus": "综合巩固",
            "exercises": [{
                "type": "拼写",
                "question": f"再拼写一次: {meaning}",
                "hint": "仔细想每个字母"
            }],
            "tip": "多写几遍加深记忆"
        }
    
    def _mask_critical_letters(self, word: str) -> str:
        """遮盖关键字母"""
        # 简单的遮盖策略：遮盖中间的元音或双写字母
        if len(word) <= 4:
            return word[0] + "_" * (len(word) - 2) + word[-1]
        
        # 遮盖第2个到倒数第2个字母中的一部分
        masked = list(word)
        for i in range(1, len(word) - 1):
            if i % 2 == 0:  # 每隔一个字母遮盖
                masked[i] = "_"
        return "".join(masked)
    
    def _generate_distractors(self, word: str) -> List[str]:
        """生成干扰项"""
        distractors = []
        
        # 常见错误变体
        if "cc" in word:
            distractors.append(word.replace("cc", "c"))
        if "ss" in word:
            distractors.append(word.replace("ss", "s"))
        
        # 元音替换
        vowels = "aeiou"
        for v in vowels:
            if v in word:
                for rv in vowels:
                    if rv != v:
                        distractors.append(word.replace(v, rv))
                        break
                break
        
        return distractors[:2]  # 最多2个干扰项
    
    def _split_syllables(self, word: str) -> str:
        """简单音节拆分"""
        # 这是一个简化版本，实际可以用更复杂的算法
        word_lower = word.lower()
        
        # 常见拆分模式
        patterns = {
            "necessary": "ne-ces-sa-ry",
            "beautiful": "beau-ti-ful",
            "environment": "en-vi-ron-ment",
            "government": "gov-ern-ment",
            "pronunciation": "pro-nun-ci-a-tion",
            "separate": "sep-a-rate",
            "definitely": "def-i-nite-ly",
            "occasion": "oc-ca-sion",
            "successful": "suc-cess-ful",
        }
        
        return patterns.get(word_lower, "-".join(word_lower[i:i+2] for i in range(0, len(word_lower), 2)))


class SymbiontVocabularyTrainer:
    """Symbiont 单词记忆训练器"""
    
    def __init__(self, data_file: str = "vocabulary_data.json"):
        self.data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            data_file
        )
        self.students: Dict[str, Student] = {}
        self.s1 = S1MemoryTrace()
        self.s2 = S2ForgettingAnalysis()
        self.mc1 = MC1MemoryConfidence()
        self.llm_generator = LLMPracticeGenerator()
        self.llm_question_bank = LLMQuestionBank()
        self.llm_question_generator = LLMQuestionGenerator()
        self.question_generator = QuestionGenerator(self.llm_question_bank)
        self.mc2 = MC2ReviewRouter()
        self.mc3 = MC3ForgettingAlert()
        self._load_data()
    
    def _load_data(self):
        """加载学生数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for student_data in data.get("students", []):
                        student = Student(
                            id=student_data["id"],
                            name=student_data["name"],
                            grade=student_data["grade"],
                            created_at=student_data.get("created_at", datetime.now().isoformat())
                        )
                        # 加载单词记忆
                        for word, mem_data in student_data.get("word_memory", {}).items():
                            student.word_memory[word] = WordMemory(**mem_data)
                        self.students[student.id] = student
            except Exception as e:
                print(f"加载数据失败: {e}")
    
    def _save_data(self):
        """保存学生数据"""
        data = {
            "students": []
        }
        for student in self.students.values():
            student_data = {
                "id": student.id,
                "name": student.name,
                "grade": student.grade,
                "created_at": student.created_at,
                "word_memory": {}
            }
            for word, memory in student.word_memory.items():
                student_data["word_memory"][word] = {
                    "word": memory.word,
                    "meaning": memory.meaning,
                    "last_review": memory.last_review,
                    "review_count": memory.review_count,
                    "error_count": memory.error_count,
                    "forgetting_curve": memory.forgetting_curve,
                    "error_patterns": memory.error_patterns,
                    "forgetting_type": memory.forgetting_type,
                    "memory_strength": memory.memory_strength
                }
            data["students"].append(student_data)
        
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
    
    def list_all_students(self) -> List[Student]:
        """列出所有学生"""
        return list(self.students.values())
    
    def select_word(self, student: Student, exclude_words: List[str] = None) -> Optional[Dict]:
        """
        基于 S1 认知模拟选择下一个要复习的单词
        
        新架构：
        1. S1模拟用户对每个单词的直觉反应
        2. 优先选择S1判断为"blank"或"hesitant"的单词
        3. 结合历史错误模式智能选题
        
        Args:
            exclude_words: 要排除的单词列表（避免连续重复）
        """
        all_words = VocabularyBank.get_all_words()
        exclude_words = exclude_words or []
        
        # 分类（基于S1认知模拟）
        blank_words = []      # S1判断：完全没印象
        hesitant_words = []   # S1判断：有点印象但不确定
        confident_words = []  # S1判断：记得很清楚
        new_words = []        # 从未学过
        
        for word_data in all_words:
            word = word_data["word"]
            # 跳过要排除的单词
            if word in exclude_words:
                continue
                
            if word in student.word_memory:
                memory = student.word_memory[word]
                # 使用新的S1认知模拟
                s1_response = self.s1.predict_response(memory, word_data)
                status = s1_response["status"]
                
                if status == "blank":
                    blank_words.append(word_data)
                elif status == "hesitant":
                    hesitant_words.append(word_data)
                else:  # confident
                    confident_words.append(word_data)
            else:
                new_words.append(word_data)
        
        # 优先级：blank > hesitant > new > confident
        # 优先复习用户"完全没印象"的单词
        if blank_words:
            return random.choice(blank_words)
        if hesitant_words:
            return random.choice(hesitant_words)
        if new_words:
            return random.choice(new_words)
        if confident_words:
            # 从confident中随机选，但优先选记忆激活程度低的
            confident_words.sort(key=lambda w: student.word_memory[w["word"]].memory_strength)
            return confident_words[0]
        
        # 如果所有单词都被排除了，返回None让调用者处理
        return None
    
    def generate_question(self, word_data: Dict, 
                          student: Student = None,
                          question_type: QuestionType = None) -> Dict:
        """生成一道练习题"""
        return self.question_generator.generate_question(word_data, student, question_type)
    
    def check_answer(self, question: Dict, user_answer: str) -> bool:
        """检查答案是否正确"""
        check_type = question.get("check_type", "exact")
        correct_answer = question.get("answer", "")
        
        user_clean = user_answer.lower().strip()
        correct_clean = correct_answer.lower().strip()
        
        if check_type == "exact":
            return user_clean == correct_clean
        elif check_type == "choice":
            # 选择题：用户输入选项字母或答案内容
            if len(user_clean) == 1 and user_clean in "abcd":
                # 用户输入了选项字母
                options = question.get("options", [])
                idx = ord(user_clean) - ord('a')
                if 0 <= idx < len(options):
                    return options[idx].lower().strip() == correct_clean
            # 用户直接输入答案
            return user_clean == correct_clean
        elif check_type == "matching":
            # 匹配题：用户输入匹配的意思
            return user_clean == correct_clean
        elif check_type == "subjective":
            # 主观题：简单检查是否包含目标单词
            return question.get("word", "").lower() in user_clean
        
        return user_clean == correct_clean
    
    def process_answer(self, student_id: str, word: str, 
                       user_answer: str, question: Dict = None) -> Dict:
        """
        处理用户答案，返回完整诊断报告
        
        新架构流程：
        1. S1模拟用户直觉认知（出题前已完成）
        2. 用户实际作答
        3. S2分析可能的错误模式（出题前已完成）
        4. 对比S1/S2预测与实际答案
        5. 更新认知模型
        """
        student = self.get_student(student_id)
        if not student:
            return {"error": "学生不存在"}
        
        word_data = VocabularyBank.get_word(word)
        if not word_data:
            return {"error": "单词不存在"}
        
        # 初始化或获取记忆状态
        if word not in student.word_memory:
            student.word_memory[word] = WordMemory(
                word=word,
                meaning=word_data["meaning"]
            )
        memory = student.word_memory[word]
        
        # 检查答案
        if question:
            is_correct = self.check_answer(question, user_answer)
        else:
            is_correct = user_answer.lower().strip() == word.lower().strip()
        
        # 更新记忆状态
        memory.last_review = datetime.now().isoformat()
        memory.review_count += 1
        if not is_correct:
            memory.error_count += 1
        
        # S1: 模拟用户直觉认知（预测用户会如何反应）
        s1_prediction = self.s1.predict_response(memory, word_data)
        
        # S2: 分析可能的错误模式（基于历史）
        s2_analysis = self.s2.analyze_potential_errors(memory, word_data, s1_prediction)
        
        # 实际错误分析：对比预测与实际
        actual_analysis = self.actual_analyzer.analyze_actual_error(
            memory, user_answer, s1_prediction, s2_analysis
        )
        
        # 记录实际错误模式
        memory.error_patterns.append(actual_analysis["error_pattern"])
        if actual_analysis["actual_error_type"] != ForgettingType.UNKNOWN:
            memory.forgetting_type = actual_analysis["actual_error_type"].value
        
        # MC1: 记忆可靠性评估（基于S1预测准确度）
        mc1_result = self.mc1.evaluate_with_prediction(
            s1_prediction, actual_analysis, memory
        )
        
        # MC2: 复习策略路由
        mc2_result = self.mc2.route(mc1_result, {
            "type": actual_analysis["actual_error_type"],
            "confidence": 0.7
        })
        
        # MC3: 遗忘预警
        mc3_result = self.mc3.check(student, memory, mc1_result)
        
        # LLM: 生成针对性练习题（如果答错）
        llm_exercises = None
        if not is_correct:
            llm_exercises = self.llm_generator.generate_exercise(
                word, word_data["meaning"],
                actual_analysis["actual_error_type"],
                actual_analysis["learning_insight"]
            )
            
            # 为该单词生成LLM题库（如果还没有或题目不够）
            if not self.llm_question_bank.has_questions(word, min_count=3):
                new_questions = self.llm_question_generator.generate_questions(
                    word, word_data["meaning"],
                    actual_analysis["actual_error_type"],
                    count=3
                )
                self.llm_question_bank.add_questions(word, new_questions)
        
        # 更新题库中该题目的使用结果
        if question:
            self.llm_question_bank.update_result(
                word, 
                question.get("type", ""),
                is_correct
            )
        
        # 保存数据
        self._save_data()
        
        return {
            "word": word,
            "meaning": word_data["meaning"],
            "user_answer": user_answer,
            "is_correct": is_correct,
            "s1": s1_prediction,           # S1: 用户直觉认知预测
            "s2": s2_analysis,             # S2: 错误模式分析
            "actual": actual_analysis,     # 实际错误分析
            "mc1": mc1_result,
            "mc2": mc2_result,
            "mc3": mc3_result,
            "hint": word_data.get("hint", ""),
            "similar": word_data.get("similar", ""),
            "llm_exercises": llm_exercises,
            "question": question  # 记录题目信息
        }
    
    def print_question(self, question: Dict):
        """打印题目"""
        print(f"\n📋 [{question.get('type', '拼写题')}]")
        print(f"   {question['prompt']}")
        
        # 根据题型显示不同内容
        # 拼写题：显示中文意思，不显示单词
        if question.get('type') == '拼写题':
            if 'meaning' in question:
                print(f"   中文意思: {question['meaning']}")
        elif 'word' in question and 'meaning' not in question.get('prompt', ''):
            print(f"   单词: {question['word']}")
        if 'meaning' in question and question.get('type') != '拼写题':
            print(f"   意思: {question['meaning']}")
        if 'sentence' in question:
            print(f"   句子: {question['sentence']}")
        if 'phonetic' in question:
            print(f"   音标: {question['phonetic']}")
        if 'options' in question:
            for i, opt in enumerate(question['options'], 1):
                print(f"      {chr(64+i)}. {opt}")
        if 'pairs' in question:
            print("   单词列表:")
            for i, pair in enumerate(question['pairs'], 1):
                print(f"      {i}. {pair['word']}")
            print("   意思列表:")
            for i, pair in enumerate(question['pairs'], 1):
                print(f"      {chr(64+i)}. {pair['meaning']}")
        if 'example' in question:
            print(f"   参考: {question['example']}")
        
        if question.get('helper_text'):
            print(f"   💡 提示: {question['helper_text']}")
    
    def print_report(self, report: Dict, verbose: bool = False):
        """
        打印诊断报告 - v3.0 认知模拟架构
        
        Args:
            report: 诊断报告
            verbose: 是否显示详细信息（默认简洁模式）
        """
        # 简洁模式：只显示核心信息
        if not verbose:
            print(f"\n{'='*60}")
            
            # 基本信息
            question = report.get('question')
            question_type = question.get('type', '拼写题') if question else '拼写题'
            if report['is_correct']:
                print(f"✅ {report['word']} ({question_type}) - 正确")
            else:
                print(f"❌ {report['word']} ({question_type}) - 错误")
                print(f"   你的答案: {report['user_answer']}")
                print(f"   正确答案: {report['word']}")
            
            # S1 认知模拟输出
            s1 = report['s1']
            s1_status = s1['status']
            if s1_status == 'confident':
                print(f"🧠 S1: 直觉上记得很清楚")
            elif s1_status == 'hesitant':
                print(f"🧠 S1: 直觉上有点模糊")
            else:
                print(f"🧠 S1: 直觉上完全没印象")
            print(f"   S1预测你会答: {s1.get('predicted_answer', '不知道')}")
            
            # S2 错误模式分析
            s2 = report['s2']
            if s2:
                primary_error = s2.get('primary_error_type', ForgettingType.UNKNOWN)
                print(f"🔍 S2: 预测错误类型 - {primary_error.value}")
            
            # 实际错误分析
            actual = report.get('actual')
            if actual:
                matches = actual.get('matches_prediction', False)
                if matches:
                    print(f"✨ 预测准确！")
                else:
                    print(f"⚠️  预测偏差，已更新认知模型")
            
            # LLM 练习题（如果答错）
            if report.get('llm_exercises'):
                print(f"\n✨ 巩固练习:")
                for i, ex in enumerate(report['llm_exercises']['exercises'][:2], 1):
                    print(f"   {i}. [{ex['type']}] {ex['question']}")
                    if 'options' in ex:
                        opts = " / ".join([f"{chr(64+j)}.{opt}" for j, opt in enumerate(ex['options'], 1)])
                        print(f"      {opts}")
            
            print(f"{'='*60}")
            return
        
        # 详细模式
        print("\n" + "="*60)
        print("📊 Symbiont 单词记忆诊断报告 v3.0")
        print("="*60)
        
        # 基本信息
        print(f"\n📝 单词: {report['word']}")
        print(f"   意思: {report['meaning']}")
        print(f"   你的答案: {report['user_answer']}")
        
        if report['is_correct']:
            print(f"   结果: ✅ 正确")
        else:
            print(f"   结果: ❌ 错误")
            print(f"   正确答案: {report['word']}")
        
        # S1 认知模拟
        s1 = report['s1']
        print(f"\n🧠 S1 用户直觉认知:")
        print(f"   直觉状态: {s1['status']}")
        print(f"   直觉描述: {s1['intuition']}")
        print(f"   S1预测答案: {s1.get('predicted_answer', '无法预测')}")
        print(f"   记忆激活度: {s1['activation_level']:.0%}")
        
        # S2 错误模式分析
        s2 = report['s2']
        if s2:
            print(f"\n🔍 S2 错误模式分析:")
            print(f"   主要错误类型: {s2['primary_error_type'].value}")
            print(f"   错误概率分布: {s2['error_likelihood']}")
            print(f"   推荐提示: {s2['recommended_hint']}")
        
        # 实际错误分析
        actual = report.get('actual')
        if actual:
            print(f"\n📊 实际错误分析:")
            print(f"   实际错误类型: {actual['actual_error_type'].value}")
            print(f"   是否匹配预测: {'✅ 是' if actual['matches_prediction'] else '❌ 否'}")
            print(f"   预测准确度: {actual['prediction_accuracy']:.0%}")
            print(f"   学习洞察: {actual['learning_insight']}")
        
        # MC1 可靠性
        print(f"\n📊 MC1 记忆可靠性:")
        print(f"   综合评分: {report['mc1']['overall_confidence']:.0%}")
        print(f"   (S1记忆强度贡献{report['mc1']['s1_contribution']:.0%} + "
              f"S2根因分析贡献{report['mc1']['s2_contribution']:.0%} + "
              f"复习稳定性贡献{report['mc1']['review_contribution']:.0%} + "
              f"最近表现贡献{report['mc1']['recent_contribution']:.0%})")
        
        # MC2 复习策略
        print(f"\n🎯 MC2 复习策略:")
        print(f"   策略: {report['mc2']['strategy']}")
        print(f"   行动: {report['mc2']['action']}")
        print(f"   下次复习: {report['mc2']['next_review_days']}天后")
        
        # MC3 预警
        if report['mc3']['needs_attention']:
            print(f"\n🚨 MC3 遗忘预警:")
            print(f"   风险评分: {report['mc3']['risk_score']:.0%}")
            for risk in report['mc3']['risks']:
                print(f"   ⚠️  {risk}")
        
        # LLM 针对性练习题（如果答错）
        if report.get('llm_exercises'):
            print(f"\n✨ 针对性巩固练习:")
            print(f"   练习重点: {report['llm_exercises']['focus']}")
            print(f"   💡 提示: {report['llm_exercises']['tip']}")
            
            for i, ex in enumerate(report['llm_exercises']['exercises'], 1):
                print(f"\n   练习{i}: [{ex['type']}]")
                print(f"   {ex['question']}")
                if 'options' in ex:
                    for j, opt in enumerate(ex['options'], 1):
                        print(f"      {chr(64+j)}. {opt}")
                if 'sentences' in ex:
                    for j, sent in enumerate(ex['sentences'], 1):
                        print(f"      {j}. {sent}")
                print(f"   💡 提示: {ex['hint']}")
        
        print("="*60)


def show_llm_bank_stats(trainer: SymbiontVocabularyTrainer):
    """显示LLM题库统计"""
    stats = trainer.llm_question_bank.get_stats()
    print("\n📚 LLM智能题库统计:")
    print(f"   覆盖单词: {stats['total_words']} 个")
    print(f"   总题目数: {stats['total_questions']} 道")
    if stats['total_words'] > 0:
        print(f"   平均每词: {stats['avg_questions_per_word']:.1f} 道")


def generate_llm_questions_for_weak_words(trainer: SymbiontVocabularyTrainer, 
                                          student: Student):
    """为薄弱单词批量生成LLM题库"""
    print("\n🤖 正在为薄弱单词生成智能题库...")
    
    weak_words = []
    for word, memory in student.word_memory.items():
        # 找出掌握不好的单词
        if memory.error_count >= 2 or memory.memory_strength < 0.5:
            weak_words.append((word, memory))
    
    if not weak_words:
        print("   暂无需要生成题库的薄弱单词")
        return
    
    generated_count = 0
    for word, memory in weak_words[:5]:  # 每次最多处理5个
        if trainer.llm_question_bank.has_questions(word, min_count=3):
            continue
        
        word_data = VocabularyBank.get_word(word)
        if not word_data:
            continue
        
        # 确定遗忘类型
        forgetting_type = ForgettingType.UNKNOWN
        if memory.forgetting_type:
            for ft in ForgettingType:
                if ft.value == memory.forgetting_type:
                    forgetting_type = ft
                    break
        
        print(f"   生成 '{word}' 的题目...", end="")
        questions = trainer.llm_question_generator.generate_questions(
            word, word_data["meaning"],
            forgetting_type,
            count=3
        )
        trainer.llm_question_bank.add_questions(word, questions)
        generated_count += 1
        print(f" ✅ ({len(questions)}道)")
    
    if generated_count > 0:
        print(f"\n✅ 已为 {generated_count} 个单词生成智能题库")
    else:
        print("   所有薄弱单词已有足够题库")


def interactive_mode():
    """交互式单词记忆模式 - 多样化题型 + LLM题库"""
    trainer = SymbiontVocabularyTrainer()
    
    print("\n" + "="*60)
    print("🧠 Symbiont 单词记忆系统 v2.1")
    print("基于 S1/S2/MC 认知架构 | 多样化题型 | LLM智能题库")
    print("="*60)
    
    # 显示题库统计
    show_llm_bank_stats(trainer)
    
    # 学生登录
    students = trainer.list_all_students()
    
    student = None
    if not students:
        print("\n📋 还没有学生，请先注册")
        name = input("学生姓名: ").strip()
        grade = input("年级 (如: 初一): ").strip()
        student = trainer.register_student(name, grade)
        print(f"\n✅ 注册成功！欢迎，{student.name}（{student.grade}）")
    else:
        print("\n📋 当前已有学生:")
        for i, s in enumerate(students, 1):
            print(f"   {i}. {s.name}（{s.grade}）- 已学{s.total_words}个单词")
        print(f"\n   0. 注册新学生")
        
        try:
            choice = int(input("\n请选择 (输入编号): ").strip())
            if choice == 0:
                name = input("学生姓名: ").strip()
                grade = input("年级 (如: 初一): ").strip()
                student = trainer.register_student(name, grade)
                print(f"\n✅ 注册成功！欢迎，{student.name}（{student.grade}）")
            elif 1 <= choice <= len(students):
                student = students[choice - 1]
                print(f"\n✅ 欢迎回来，{student.name}！")
                
                # 为薄弱单词生成LLM题库
                generate_llm_questions_for_weak_words(trainer, student)
            else:
                print("❌ 无效的选择")
                return
        except ValueError:
            print("❌ 请输入数字")
            return
    
    # 单词练习循环
    just_failed_words = []
    
    while True:
        print("\n" + "-"*60)
        
        # 选择单词（排除刚错的）
        word_data = trainer.select_word(student, exclude_words=just_failed_words)
        if word_data is None:
            word_data = trainer.select_word(student)
        
        if not word_data:
            print("暂无可用单词")
            break
        
        word = word_data["word"]
        just_failed_words = []
        
        # 生成题目（多样化题型，优先使用LLM题库）
        question = trainer.generate_question(word_data, student)
        
        # 显示题目来源
        if trainer.llm_question_bank.has_questions(word):
            stats = trainer.llm_question_bank.get_stats(word)
            print(f"   📚 LLM题库: {stats['count']}道题目 | 平均正确率{stats['avg_accuracy']:.0%}")
        
        # 显示题目
        trainer.print_question(question)
        
        # 如果有记忆提示，显示复习次数
        if word in student.word_memory:
            memory = student.word_memory[word]
            if memory.review_count > 0:
                print(f"   📊 复习次数: {memory.review_count}次")
        
        user_input = input("\n你的答案: ").strip()
        
        if user_input.lower() in ['exit', 'quit', '退出']:
            break
        
        # 处理答案（传入题目信息）
        report = trainer.process_answer(student.id, word, user_input, question)
        
        # 如果答错了，记录这个单词，下次排除
        if not report['is_correct']:
            just_failed_words.append(word)
        
        # 简洁输出
        trainer.print_report(report, verbose=False)
        
        # 自动继续
        print("\n[按 Ctrl+C 退出练习]")
        try:
            input("按回车继续...")
        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
    
    # 显示最终统计
    print("\n" + "="*60)
    print("📊 本次练习统计")
    print("="*60)
    show_llm_bank_stats(trainer)
    
    print("\n" + "="*60)
    print("👋 再见！记得按系统建议的时间复习哦~")
    print("="*60)


def demo_llm_bank_mode():
    """演示LLM题库功能"""
    trainer = SymbiontVocabularyTrainer()
    
    print("\n" + "="*60)
    print("🎬 LLM智能题库演示")
    print("="*60)
    
    # 显示初始状态
    print("\n[初始状态]")
    show_llm_bank_stats(trainer)
    
    # 模拟答错生成题库
    test_words = [
        ("necessary", "neccessary", ForgettingType.SPELLING_PATTERN),
        ("affect", "effect", ForgettingType.SIMILAR_FORM),
        ("beautiful", "beautifull", ForgettingType.SPELLING_PATTERN),
    ]
    
    print("\n[模拟答错，生成针对性题库]")
    for word, wrong_answer, forgetting_type in test_words:
        word_data = VocabularyBank.get_word(word)
        if not word_data:
            continue
        
        print(f"\n📌 单词: {word} ({word_data['meaning']})")
        print(f"   错误答案: {wrong_answer}")
        print(f"   遗忘类型: {forgetting_type.value}")
        
        # 生成题目
        questions = trainer.llm_question_generator.generate_questions(
            word, word_data["meaning"],
            forgetting_type,
            count=3
        )
        trainer.llm_question_bank.add_questions(word, questions)
        
        print(f"   ✅ 生成 {len(questions)} 道题目:")
        for i, q in enumerate(questions, 1):
            print(f"      {i}. [{q['type']}] {q['prompt'][:30]}...")
    
    # 显示最终状态
    print("\n[最终状态]")
    show_llm_bank_stats(trainer)
    
    # 演示从题库取题
    print("\n[演示从题库取题]")
    for word, _, _ in test_words[:2]:
        question = trainer.llm_question_bank.get_question(word)
        if question:
            print(f"\n📋 '{word}' 的题目:")
            print(f"   类型: {question['type']}")
            print(f"   题目: {question.get('prompt', '')}")


def demo_mode():
    """演示模式"""
    trainer = SymbiontVocabularyTrainer()
    
    print("\n" + "="*60)
    print("🎬 Symbiont 单词记忆 - 演示模式")
    print("="*60)
    
    # 注册学生
    student = trainer.register_student("小明", "初一")
    print(f"\n[步骤1] 注册学生: {student.name} ({student.grade})")
    
    # 模拟答题场景
    test_cases = [
        # (单词, 答案, 描述)
        ("necessary", "necessary", "第一次正确记住"),
        ("necessary", "neccessary", "第二次多写了一个c"),
        ("affect", "effect", "形近词混淆"),
        ("beautiful", "beautiful", "基础词正确"),
        ("necessary", "neccessary", "第三次还是多写c"),
    ]
    
    print("\n[步骤2] 模拟记忆过程")
    print("-"*60)
    
    for word, answer, desc in test_cases:
        word_data = VocabularyBank.get_word(word)
        print(f"\n📌 {desc}")
        print(f"   单词: {word} ({word_data['meaning']})")
        print(f"   答案: {answer}")
        
        report = trainer.process_answer(student.id, word, answer)
        trainer.print_report(report)
        
        # input("\n按回车继续...")
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--demo":
            demo_mode()
        elif sys.argv[1] == "--demo-bank":
            demo_llm_bank_mode()
        else:
            interactive_mode()
    else:
        interactive_mode()
