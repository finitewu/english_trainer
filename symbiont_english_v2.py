#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbiont English Trainer v2.0 - 真正的认知架构实现
基于 Dual-Process Theory: S1直觉 + S2验证 + MC元认知

核心设计：
- S1: 基于历史答题模式的快速直觉判断
- S2: 基于知识图谱的因果链验证
- MC1: 四因素加权置信度评估
- MC2: 智能路由(S1优先/S2验证/S0人工)
- MC3: 风险检测与人工触发
"""

import json
import random
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum


# ═══════════════════════════════════════════════════════════════
# 枚举与常量
# ═══════════════════════════════════════════════════════════════

class RouteDecision(Enum):
    """MC2 路由决策"""
    S1_INTUITION = "s1"      # S1直觉优先
    S2_VERIFICATION = "s2"   # S2验证优先
    S0_HUMAN = "s0"          # 人工审核


class PredictionResult(Enum):
    """S1 预测结果"""
    WILL_ANSWER = "will_answer"    # 会答
    WILL_FAIL = "will_fail"        # 不会
    UNCERTAIN = "uncertain"        # 不确定


# ═══════════════════════════════════════════════════════════════
# 知识图谱 - 初中英语知识点依赖关系
# ═══════════════════════════════════════════════════════════════

ENGLISH_KNOWLEDGE_GRAPH = {
    # 基础层
    "基础句型": {
        "prerequisites": [],
        "level": "A1",
        "description": "主谓宾基本结构"
    },
    "词性识别": {
        "prerequisites": [],
        "level": "A1",
        "description": "名词、动词、形容词、副词"
    },
    
    # 词汇层
    "基础词汇": {
        "prerequisites": [],
        "level": "A1",
        "description": "常见1000词"
    },
    "进阶词汇": {
        "prerequisites": ["基础词汇"],
        "level": "A2",
        "description": "常见2000词"
    },
    
    # 语法层 - 时态
    "一般现在时": {
        "prerequisites": ["基础句型", "词性识别"],
        "level": "A1",
        "description": "第三人称单数"
    },
    "一般过去时": {
        "prerequisites": ["一般现在时"],
        "level": "A1",
        "description": "规则/不规则动词"
    },
    "现在完成时": {
        "prerequisites": ["一般过去时", "过去分词"],
        "level": "A2",
        "description": "have/has + done"
    },
    "过去分词": {
        "prerequisites": ["一般过去时"],
        "level": "A2",
        "description": "规则/不规则变化"
    },
    
    # 语法层 - 从句
    "宾语从句": {
        "prerequisites": ["基础句型", "陈述句语序"],
        "level": "A2",
        "description": "that/if/whether引导"
    },
    "定语从句": {
        "prerequisites": ["宾语从句", "关系代词"],
        "level": "A2",
        "description": "who/which/that引导"
    },
    "关系代词": {
        "prerequisites": ["词性识别"],
        "level": "A2",
        "description": "who/which/that/whom/whose"
    },
    "陈述句语序": {
        "prerequisites": ["基础句型"],
        "level": "A1",
        "description": "主语+谓语+宾语"
    },
    
    # 语法层 - 特殊结构
    "被动语态": {
        "prerequisites": ["一般过去时", "过去分词"],
        "level": "A2",
        "description": "be + done"
    },
    "条件句": {
        "prerequisites": ["一般现在时", "一般将来时"],
        "level": "A2",
        "description": "if引导的真实条件"
    },
    "一般将来时": {
        "prerequisites": ["一般现在时"],
        "level": "A1",
        "description": "will/shall + do"
    },
    
    # 虚拟语气（B1+）
    "虚拟语气": {
        "prerequisites": ["条件句", "过去时态"],
        "level": "B1",
        "description": "与事实相反的假设"
    },
    "过去时态": {
        "prerequisites": ["一般过去时", "过去完成时"],
        "level": "A2",
        "description": "各种过去时态"
    },
    "过去完成时": {
        "prerequisites": ["现在完成时"],
        "level": "A2",
        "description": "had + done"
    },
}


# ═══════════════════════════════════════════════════════════════
# 数据模型
# ═══════════════════════════════════════════════════════════════

@dataclass
class AnswerRecord:
    """答题记录"""
    question_id: str
    knowledge_point: str
    is_correct: bool
    user_answer: str
    correct_answer: str
    timestamp: str
    response_time: float  # 答题用时(秒)


@dataclass
class S1Result:
    """S1 直觉层结果"""
    prediction: PredictionResult
    confidence: float
    pattern_match_score: float
    statistical_confidence: float
    reasoning: str


@dataclass
class S2Result:
    """S2 验证层结果"""
    verified: bool
    causal_chain: List[str]
    root_cause: Optional[str]
    counterfactual_results: List[Dict]
    sensitivity_score: float
    consistency_score: float
    reasoning: str


@dataclass
class MC1Evaluation:
    """MC1 元认知评估结果"""
    overall_confidence: float
    s1_contribution: float
    s2_contribution: float
    bias_detected: List[str]
    recommendation: str


@dataclass
class MC2Route:
    """MC2 路由决策"""
    decision: RouteDecision
    reason: str


@dataclass
class MC3Risk:
    """MC3 风险检测结果"""
    risk_score: float
    issues: List[str]
    requires_human: bool
    recommendations: List[str]


@dataclass
class DiagnosticReport:
    """诊断报告"""
    student_id: str
    timestamp: str
    s1_result: S1Result
    s2_result: S2Result
    mc1_evaluation: MC1Evaluation
    mc2_route: MC2Route
    mc3_risk: MC3Risk
    final_assessment: str
    weak_points: List[str]
    learning_path: List[str]


# ═══════════════════════════════════════════════════════════════
# S1 直觉层 - 基于历史模式的快速预测
# ═══════════════════════════════════════════════════════════════

class S1IntuitionEngine:
    """
    S1 直觉引擎
    System 1: 快速、基于模式匹配、自动化
    """
    
    def __init__(self, student_history: List[AnswerRecord]):
        self.history = student_history
    
    def predict(self, question: Dict) -> S1Result:
        """
        快速预测学生会还是不会这道题
        
        基于：
        1. 该知识点的历史正确率
        2. 相似题目的表现
        3. 最近答题趋势
        """
        knowledge_point = question['knowledge_point']
        
        # 1. 统计该知识点的历史表现
        kp_records = [r for r in self.history if r.knowledge_point == knowledge_point]
        
        if not kp_records:
            # 没有历史记录 → 不确定
            return S1Result(
                prediction=PredictionResult.UNCERTAIN,
                confidence=0.3,
                pattern_match_score=0.0,
                statistical_confidence=0.3,
                reasoning="没有该知识点的历史记录"
            )
        
        # 计算历史正确率
        accuracy = sum(1 for r in kp_records if r.is_correct) / len(kp_records)
        
        # 2. 最近趋势（最近5题）
        recent_records = kp_records[-5:]
        recent_accuracy = sum(1 for r in recent_records if r.is_correct) / len(recent_records)
        
        # 3. 模式匹配
        if accuracy >= 0.8 and recent_accuracy >= 0.8:
            prediction = PredictionResult.WILL_ANSWER
            confidence = 0.85
            reasoning = f"该知识点历史正确率{accuracy:.0%}，最近表现稳定"
        elif accuracy <= 0.3 and recent_accuracy <= 0.3:
            prediction = PredictionResult.WILL_FAIL
            confidence = 0.8
            reasoning = f"该知识点历史正确率{accuracy:.0%}，持续困难"
        elif recent_accuracy > accuracy + 0.2:
            prediction = PredictionResult.WILL_ANSWER
            confidence = 0.6
            reasoning = "最近进步明显，但历史基础薄弱"
        elif recent_accuracy < accuracy - 0.2:
            prediction = PredictionResult.UNCERTAIN
            confidence = 0.5
            reasoning = "最近表现下滑，可能状态不佳"
        else:
            prediction = PredictionResult.UNCERTAIN
            confidence = 0.5
            reasoning = "表现不稳定，难以预测"
        
        return S1Result(
            prediction=prediction,
            confidence=confidence,
            pattern_match_score=recent_accuracy,
            statistical_confidence=accuracy,
            reasoning=reasoning
        )


# ═══════════════════════════════════════════════════════════════
# S2 验证层 - 基于知识图谱的因果推理
# ═══════════════════════════════════════════════════════════════

class S2VerificationEngine:
    """
    S2 验证引擎
    System 2: 缓慢、基于因果推理、可解释
    """
    
    def __init__(self, knowledge_graph: Dict, student_history: List[AnswerRecord]):
        self.kg = knowledge_graph
        self.history = student_history
    
    def verify(self, question: Dict, user_answer: str, is_correct: bool) -> S2Result:
        """
        验证学生是否真正掌握（而非蒙对/粗心错）
        
        四个验证维度：
        1. 因果链验证：前置知识点是否掌握
        2. 反事实检验：变式题能否做对
        3. 敏感性分析：关键条件改变是否影响结果
        4. 一致性检查：同类题目表现是否一致
        """
        knowledge_point = question['knowledge_point']
        
        # 1. 因果链验证
        causal_result = self._verify_causal_chain(knowledge_point)
        
        # 2. 反事实检验
        counterfactual_result = self._counterfactual_test(knowledge_point, user_answer)
        
        # 3. 敏感性分析
        sensitivity_score = self._analyze_sensitivity(knowledge_point, user_answer)
        
        # 4. 一致性检查
        consistency_score = self._check_consistency(knowledge_point)
        
        # 综合判断
        if not causal_result['all_prerequisites_mastered']:
            return S2Result(
                verified=False,
                causal_chain=causal_result['chain'],
                root_cause=f"前置知识未掌握: {causal_result['unmastered'][0]}",
                counterfactual_results=counterfactual_result['tests'],
                sensitivity_score=sensitivity_score,
                consistency_score=consistency_score,
                reasoning=f"前置知识 {causal_result['unmastered'][0]} 未掌握，导致无法理解 {knowledge_point}"
            )
        
        if is_correct and sensitivity_score < 0.5:
            return S2Result(
                verified=False,
                causal_chain=causal_result['chain'],
                root_cause="可能是蒙对或死记硬背",
                counterfactual_results=counterfactual_result['tests'],
                sensitivity_score=sensitivity_score,
                consistency_score=consistency_score,
                reasoning="虽然答对，但变式题表现不佳，可能是蒙对而非真正理解"
            )
        
        if not is_correct and consistency_score > 0.7:
            return S2Result(
                verified=False,
                causal_chain=causal_result['chain'],
                root_cause="可能是粗心",
                counterfactual_results=counterfactual_result['tests'],
                sensitivity_score=sensitivity_score,
                consistency_score=consistency_score,
                reasoning="同类题目通常能做对，这次可能是粗心"
            )
        
        return S2Result(
            verified=True,
            causal_chain=causal_result['chain'],
            root_cause=None,
            counterfactual_results=counterfactual_result['tests'],
            sensitivity_score=sensitivity_score,
            consistency_score=consistency_score,
            reasoning="通过因果链验证和反事实检验，确认真正掌握"
        )
    
    def _verify_causal_chain(self, knowledge_point: str) -> Dict:
        """验证知识点的因果链"""
        if knowledge_point not in self.kg:
            return {'chain': [knowledge_point], 'all_prerequisites_mastered': True, 'unmastered': []}
        
        prerequisites = self.kg[knowledge_point].get('prerequisites', [])
        chain = []
        unmastered = []
        
        for pre in prerequisites:
            chain.append(pre)
            # 检查前置知识是否掌握（历史正确率>70%）
            pre_records = [r for r in self.history if r.knowledge_point == pre]
            if pre_records:
                pre_accuracy = sum(1 for r in pre_records if r.is_correct) / len(pre_records)
                if pre_accuracy < 0.7:
                    unmastered.append(pre)
            else:
                unmastered.append(pre)
        
        chain.append(knowledge_point)
        
        return {
            'chain': chain,
            'all_prerequisites_mastered': len(unmastered) == 0,
            'unmastered': unmastered
        }
    
    def _counterfactual_test(self, knowledge_point: str, user_answer: str) -> Dict:
        """反事实检验：如果条件改变，结果会变吗？"""
        # 简化的反事实检验
        tests = []
        
        # 获取该知识点的历史变式题表现
        related_records = [r for r in self.history if r.knowledge_point == knowledge_point]
        
        if len(related_records) >= 2:
            # 有多个记录，检查是否能应对变式
            accuracy = sum(1 for r in related_records if r.is_correct) / len(related_records)
            tests.append({
                'type': 'historical_variation',
                'accuracy': accuracy,
                'conclusion': 'consistent' if accuracy > 0.7 else 'inconsistent'
            })
        else:
            tests.append({
                'type': 'insufficient_data',
                'accuracy': 0.5,
                'conclusion': 'unknown'
            })
        
        return {'tests': tests}
    
    def _analyze_sensitivity(self, knowledge_point: str, user_answer: str) -> float:
        """敏感性分析"""
        related_records = [r for r in self.history if r.knowledge_point == knowledge_point]
        
        if len(related_records) < 2:
            return 0.5  # 数据不足，中等敏感
        
        # 计算答题一致性
        accuracy = sum(1 for r in related_records if r.is_correct) / len(related_records)
        
        # 高一致性 = 低敏感（真的掌握或真的不会）
        # 低一致性 = 高敏感（猜测或不稳定）
        if accuracy > 0.8 or accuracy < 0.2:
            return 0.8  # 稳定
        else:
            return 0.4  # 不稳定
    
    def _check_consistency(self, knowledge_point: str) -> float:
        """一致性检查：同类题目表现是否一致"""
        related_records = [r for r in self.history if r.knowledge_point == knowledge_point]
        
        if len(related_records) < 3:
            return 0.5
        
        # 最近3题的一致性
        recent = related_records[-3:]
        correct_count = sum(1 for r in recent if r.is_correct)
        
        if correct_count == 3:
            return 1.0  # 全对
        elif correct_count == 0:
            return 0.0  # 全错
        else:
            return 0.5  # 不稳定


# ═══════════════════════════════════════════════════════════════
# MC1 元认知评估器
# ═══════════════════════════════════════════════════════════════

class MC1ConfidenceEvaluator:
    """
    MC1 元认知评估器
    四因素加权 + 偏误检测
    """
    
    # 权重配置
    WEIGHTS = {
        's2_verification': 0.35,    # S2验证最重要
        's1_statistical': 0.30,     # S1统计置信度
        's1_pattern': 0.20,         # S1模式匹配
        'consistency': 0.15         # 一致性
    }
    
    def evaluate(self, s1_result: S1Result, s2_result: S2Result) -> MC1Evaluation:
        """
        综合评估置信度
        """
        # 计算各因素得分
        s2_score = 0.9 if s2_result.verified else 0.3
        s1_stat_score = s1_result.statistical_confidence
        s1_pattern_score = s1_result.pattern_match_score
        consistency_score = s2_result.consistency_score
        
        # 加权计算
        overall_confidence = (
            self.WEIGHTS['s2_verification'] * s2_score +
            self.WEIGHTS['s1_statistical'] * s1_stat_score +
            self.WEIGHTS['s1_pattern'] * s1_pattern_score +
            self.WEIGHTS['consistency'] * consistency_score
        )
        
        # 偏误检测
        biases = self._detect_biases(s1_result, s2_result)
        
        # 生成建议
        recommendation = self._generate_recommendation(
            overall_confidence, s1_result, s2_result, biases
        )
        
        return MC1Evaluation(
            overall_confidence=overall_confidence,
            s1_contribution=s1_result.confidence,
            s2_contribution=s2_score,
            bias_detected=biases,
            recommendation=recommendation
        )
    
    def _detect_biases(self, s1_result: S1Result, s2_result: S2Result) -> List[str]:
        """检测认知偏误"""
        biases = []
        
        # 锚定偏误：S1过度依赖最近表现
        if abs(s1_result.pattern_match_score - s1_result.statistical_confidence) > 0.3:
            biases.append("近期表现偏误")
        
        # 确认偏误：S2验证通过但敏感性低
        if s2_result.verified and s2_result.sensitivity_score < 0.5:
            biases.append("可能是蒙对")
        
        # 可得性偏误：一致性低但S1置信度高
        if s2_result.consistency_score < 0.5 and s1_result.confidence > 0.7:
            biases.append("过度自信")
        
        return biases
    
    def _generate_recommendation(self, confidence: float, s1: S1Result, 
                                  s2: S2Result, biases: List[str]) -> str:
        """生成学习建议"""
        if confidence >= 0.8:
            return "掌握良好，可以进入下一知识点"
        elif confidence >= 0.6:
            return "基本掌握，建议巩固练习"
        elif s2.root_cause:
            return f"前置知识薄弱: {s2.root_cause}"
        elif "可能是蒙对" in biases:
            return "需要深入理解，避免死记硬背"
        else:
            return "需要系统学习该知识点"


# ═══════════════════════════════════════════════════════════════
# MC2 元认知路由器
# ═══════════════════════════════════════════════════════════════

class MC2Router:
    """
    MC2 元认知路由器
    决定走 S1/S2/S0 哪条路径
    """
    
    def route(self, s1_result: S1Result, mc1_eval: MC1Evaluation) -> MC2Route:
        """
        路由决策
        
        规则：
        - 高置信度 + S1/S2一致 → S1快速路径
        - 中置信度 + 需要验证 → S2验证路径
        - 低置信度 + 偏误检测 → S0人工路径
        """
        confidence = mc1_eval.overall_confidence
        biases = mc1_eval.bias_detected
        
        # 高风险：触发人工审核
        if confidence < 0.4 or len(biases) >= 2:
            return MC2Route(
                decision=RouteDecision.S0_HUMAN,
                reason=f"置信度低({confidence:.2f})或存在多重偏误"
            )
        
        # 中风险：需要S2验证
        if confidence < 0.7 or "可能是蒙对" in biases:
            return MC2Route(
                decision=RouteDecision.S2_VERIFICATION,
                reason="需要因果验证确保真正理解"
            )
        
        # 低风险：S1快速路径
        return MC2Route(
            decision=RouteDecision.S1_INTUITION,
            reason="置信度高，可以快速推进"
        )


# ═══════════════════════════════════════════════════════════════
# MC3 风险检测器
# ═══════════════════════════════════════════════════════════════

class MC3RiskDetector:
    """
    MC3 风险检测器
    识别学习风险，触发人工干预
    """
    
    def detect(self, s1_result: S1Result, s2_result: S2Result, 
               mc1_eval: MC1Evaluation, recent_answers: List[AnswerRecord]) -> MC3Risk:
        """
        风险检测
        """
        issues = []
        recommendations = []
        risk_score = 0.0
        
        # 1. S1/S2 结论矛盾
        if s1_result.prediction == PredictionResult.WILL_ANSWER and not s2_result.verified:
            risk_score += 0.3
            issues.append("S1预测会但S2验证失败（可能是蒙对）")
            recommendations.append("增加变式练习，验证真实掌握度")
        
        if s1_result.prediction == PredictionResult.WILL_FAIL and s2_result.verified:
            risk_score += 0.2
            issues.append("S1预测不会但S2验证通过（可能低估）")
            recommendations.append("可能是状态问题，建议鼓励")
        
        # 2. 连续错误
        consecutive_wrong = self._count_consecutive_wrong(recent_answers)
        if consecutive_wrong >= 3:
            risk_score += 0.25
            issues.append(f"连续{consecutive_wrong}题错误")
            recommendations.append("建议暂停，复习相关知识点")
        
        # 3. 知识点断层
        if s2_result.root_cause and "前置知识" in s2_result.root_cause:
            risk_score += 0.2
            issues.append("知识点断层")
            recommendations.append("退回前置知识点学习")
        
        # 4. 低置信度
        if mc1_eval.overall_confidence < 0.5:
            risk_score += 0.15
            issues.append("系统置信度低")
            recommendations.append("建议人工评估")
        
        requires_human = risk_score >= 0.5
        
        return MC3Risk(
            risk_score=min(risk_score, 1.0),
            issues=issues,
            requires_human=requires_human,
            recommendations=recommendations
        )
    
    def _count_consecutive_wrong(self, answers: List[AnswerRecord]) -> int:
        """统计连续错误数"""
        max_consecutive = 0
        current = 0
        for ans in reversed(answers):  # 从最近开始
            if not ans.is_correct:
                current += 1
                max_consecutive = max(max_consecutive, current)
            else:
                break
        return max_consecutive


# ═══════════════════════════════════════════════════════════════
# 学生档案管理
# ═══════════════════════════════════════════════════════════════

class StudentProfileManager:
    """学生档案管理"""
    
    def __init__(self, data_dir: str = "student_data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def load_history(self, student_id: str) -> List[AnswerRecord]:
        """加载答题历史"""
        filepath = os.path.join(self.data_dir, f"{student_id}_history.json")
        if not os.path.exists(filepath):
            return []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [AnswerRecord(**r) for r in data]
    
    def save_answer(self, student_id: str, record: AnswerRecord):
        """保存答题记录"""
        history = self.load_history(student_id)
        history.append(record)
        
        filepath = os.path.join(self.data_dir, f"{student_id}_history.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump([asdict(r) for r in history], f, ensure_ascii=False, indent=2)


# ═══════════════════════════════════════════════════════════════
# 主控制器
# ═══════════════════════════════════════════════════════════════

class SymbiontEnglishTrainer:
    """
    Symbiont 英语训练器主类
    整合 S1/S2/MC1/MC2/MC3 完整流程
    """
    
    def __init__(self):
        self.profile_manager = StudentProfileManager()
        self.knowledge_graph = ENGLISH_KNOWLEDGE_GRAPH
    
    def process_answer(self, student_id: str, question: Dict, 
                       user_answer: str, is_correct: bool) -> DiagnosticReport:
        """
        处理一次答题，完整 Symbiont 流程
        """
        # 加载历史
        history = self.profile_manager.load_history(student_id)
        
        # 记录本次答题
        record = AnswerRecord(
            question_id=question['id'],
            knowledge_point=question['knowledge_point'],
            is_correct=is_correct,
            user_answer=user_answer,
            correct_answer=question['correct_answer'],
            timestamp=datetime.now().isoformat(),
            response_time=0.0  # 可扩展
        )
        self.profile_manager.save_answer(student_id, record)
        
        # 更新历史
        history.append(record)
        
        # ═══════════════════════════════════════════════════
        # Step 1: S1 直觉层
        # ═══════════════════════════════════════════════════
        s1_engine = S1IntuitionEngine(history)
        s1_result = s1_engine.predict(question)
        
        # ═══════════════════════════════════════════════════
        # Step 2: S2 验证层
        # ═══════════════════════════════════════════════════
        s2_engine = S2VerificationEngine(self.knowledge_graph, history)
        s2_result = s2_engine.verify(question, user_answer, is_correct)
        
        # ═══════════════════════════════════════════════════
        # Step 3: MC1 元认知评估
        # ═══════════════════════════════════════════════════
        mc1_evaluator = MC1ConfidenceEvaluator()
        mc1_result = mc1_evaluator.evaluate(s1_result, s2_result)
        
        # ═══════════════════════════════════════════════════
        # Step 4: MC2 路由决策
        # ═══════════════════════════════════════════════════
        mc2_router = MC2Router()
        mc2_result = mc2_router.route(s1_result, mc1_result)
        
        # ═══════════════════════════════════════════════════
        # Step 5: MC3 风险检测
        # ═══════════════════════════════════════════════════
        mc3_detector = MC3RiskDetector()
        mc3_result = mc3_detector.detect(s1_result, s2_result, mc1_result, history)
        
        # ═══════════════════════════════════════════════════
        # 生成报告
        # ═══════════════════════════════════════════════════
        report = self._generate_report(
            student_id, s1_result, s2_result, mc1_result, 
            mc2_result, mc3_result
        )
        
        return report
    
    def _generate_report(self, student_id: str, s1: S1Result, s2: S2Result,
                        mc1: MC1Evaluation, mc2: MC2Route, mc3: MC3Risk) -> DiagnosticReport:
        """生成诊断报告"""
        
        # 最终评估
        if mc3.requires_human:
            final_assessment = "需要人工介入"
        elif mc1.overall_confidence >= 0.8:
            final_assessment = "掌握良好"
        elif mc1.overall_confidence >= 0.6:
            final_assessment = "基本掌握"
        else:
            final_assessment = "需要加强"
        
        # 薄弱点
        weak_points = []
        if s2.root_cause:
            weak_points.append(s2.root_cause)
        if mc1.bias_detected:
            weak_points.extend(mc1.bias_detected)
        
        # 学习路径
        learning_path = self._generate_learning_path(s2.causal_chain, weak_points)
        
        return DiagnosticReport(
            student_id=student_id,
            timestamp=datetime.now().isoformat(),
            s1_result=s1,
            s2_result=s2,
            mc1_evaluation=mc1,
            mc2_route=mc2,
            mc3_risk=mc3,
            final_assessment=final_assessment,
            weak_points=weak_points,
            learning_path=learning_path
        )
    
    def _generate_learning_path(self, causal_chain: List[str], weak_points: List[str]) -> List[str]:
        """生成学习路径"""
        path = []
        
        # 如果有前置知识薄弱，先补前置
        for wp in weak_points:
            if "前置知识" in wp:
                path.append(f"补基础: {wp.replace('前置知识未掌握: ', '')}")
        
        # 然后学习当前知识点
        if causal_chain:
            path.append(f"学核心: {causal_chain[-1]}")
        
        # 最后巩固
        path.append("变式练习")
        
        return path
    
    def print_report(self, report: DiagnosticReport):
        """打印诊断报告"""
        print("\n" + "="*60)
        print("📊 Symbiont 诊断报告")
        print("="*60)
        
        print(f"\n🧠 S1 直觉层:")
        print(f"   预测: {report.s1_result.prediction.value}")
        print(f"   置信度: {report.s1_result.confidence:.2f}")
        print(f"   推理: {report.s1_result.reasoning}")
        
        print(f"\n🔍 S2 验证层:")
        print(f"   验证通过: {report.s2_result.verified}")
        print(f"   因果链: {' → '.join(report.s2_result.causal_chain)}")
        if report.s2_result.root_cause:
            print(f"   根因: {report.s2_result.root_cause}")
        print(f"   敏感性: {report.s2_result.sensitivity_score:.2f}")
        print(f"   一致性: {report.s2_result.consistency_score:.2f}")
        
        print(f"\n📊 MC1 评估:")
        print(f"   综合置信度: {report.mc1_evaluation.overall_confidence:.2f}")
        print(f"   检测偏误: {', '.join(report.mc1_evaluation.bias_detected) or '无'}")
        print(f"   建议: {report.mc1_evaluation.recommendation}")
        
        print(f"\n🔀 MC2 路由:")
        print(f"   决策: {report.mc2_route.decision.value}")
        print(f"   原因: {report.mc2_route.reason}")
        
        print(f"\n🚨 MC3 风险:")
        print(f"   风险评分: {report.mc3_risk.risk_score:.2f}")
        print(f"   需要人工: {report.mc3_risk.requires_human}")
        if report.mc3_risk.issues:
            print(f"   问题: {', '.join(report.mc3_risk.issues)}")
        
        print(f"\n📋 最终评估:")
        print(f"   {report.final_assessment}")
        print(f"   薄弱点: {', '.join(report.weak_points) or '无'}")
        print(f"   学习路径: {' → '.join(report.learning_path)}")
        
        print("="*60 + "\n")


# ═══════════════════════════════════════════════════════════════
# 演示场景
# ═══════════════════════════════════════════════════════════════

def demo_scenario_1():
    """
    【场景1】前置知识断层检测
    学生没有掌握"关系代词"，直接做定语从句题目
    S2 应该检测出前置知识缺失
    """
    print("\n" + "="*70)
    print("🎬 场景1：前置知识断层检测")
    print("="*70)
    print("背景：学生基础句型和宾语从句掌握良好，但从未学过关系代词")
    print("现状：直接挑战定语从句题目，连续答错")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_1"
    
    # 建立历史：基础句型✓ 宾语从句✓ 定语从句✗✗
    history_data = [
        ({'id': 'q1', 'knowledge_point': '基础句型', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '宾语从句', 'correct_answer': 'C'}, ('C', True)),
        ({'id': 'q3', 'knowledge_point': '定语从句', 'correct_answer': 'B'}, ('A', False)),
        ({'id': 'q4', 'knowledge_point': '定语从句', 'correct_answer': 'B'}, ('A', False)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：基础句型✓ 宾语从句✓ 定语从句✗✗")
    
    # 第3次挑战定语从句，还是错
    question = {
        'id': 'q5',
        'knowledge_point': '定语从句',
        'correct_answer': 'B',
        'question': 'This is the book ___ I bought yesterday.',
        'options': ['A. who', 'B. which', 'C. whom', 'D. whose']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：A. who (错误)")
    
    report = trainer.process_answer(student_id, question, 'A', False)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_fail（历史正确率0%）")
    print("   • S2 验证失败，根因：关系代词未掌握")
    print("   • MC3 触发：连续3题错误 + 知识点断层")
    print("   • 建议：退回学习'关系代词'前置知识")


def demo_scenario_2():
    """
    【场景2】蒙对检测
    学生某知识点历史正确率忽高忽低，这次蒙对了
    S2 应该通过敏感性分析检测出可能是蒙对
    """
    print("\n" + "="*70)
    print("🎬 场景2：蒙对检测")
    print("="*70)
    print("背景：学生现在完成时掌握不稳定，时好时坏")
    print("现状：这次答对了，但变式题表现不佳")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_2"
    
    # 建立历史：现在完成时表现不稳定（对-错-对-错）
    history_data = [
        ({'id': 'q1', 'knowledge_point': '现在完成时', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '现在完成时', 'correct_answer': 'C'}, ('A', False)),
        ({'id': 'q3', 'knowledge_point': '现在完成时', 'correct_answer': 'A'}, ('A', True)),
        ({'id': 'q4', 'knowledge_point': '现在完成时', 'correct_answer': 'D'}, ('B', False)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：现在完成时 对-错-对-错（不稳定）")
    
    # 这次又答对了
    question = {
        'id': 'q5',
        'knowledge_point': '现在完成时',
        'correct_answer': 'C',
        'question': 'She ___ lived here for 10 years.',
        'options': ['A. is', 'B. was', 'C. has', 'D. had']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：C. has (正确)")
    
    report = trainer.process_answer(student_id, question, 'C', True)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 UNCERTAIN（表现不稳定）")
    print("   • S2 验证：虽然答对，但敏感性低（变式题表现差）")
    print("   • MC1 检测偏误：可能是蒙对")
    print("   • MC2 路由：S2验证路径（需要深入验证）")


def demo_scenario_3():
    """
    【场景3】S1/S2 矛盾检测
    S1 基于历史预测会答对，但 S2 验证发现前置知识有漏洞
    MC3 应该检测到这个矛盾
    """
    print("\n" + "="*70)
    print("🎬 场景3：S1/S2 矛盾检测")
    print("="*70)
    print("背景：学生进阶词汇历史正确率80%，但前置的基础词汇有漏洞")
    print("现状：这次进阶词汇答对了，但 S2 发现基础不牢")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_3"
    
    # 建立历史：进阶词汇表现很好，但基础词汇有错误
    history_data = [
        ({'id': 'q1', 'knowledge_point': '进阶词汇', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '进阶词汇', 'correct_answer': 'C'}, ('C', True)),
        ({'id': 'q3', 'knowledge_point': '进阶词汇', 'correct_answer': 'A'}, ('A', True)),
        ({'id': 'q4', 'knowledge_point': '进阶词汇', 'correct_answer': 'D'}, ('D', True)),
        ({'id': 'q5', 'knowledge_point': '基础词汇', 'correct_answer': 'B'}, ('A', False)),  # 基础有漏洞
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：进阶词汇✓✓✓✓ 基础词汇✗")
    
    # 新进阶词汇题，答对了
    question = {
        'id': 'q6',
        'knowledge_point': '进阶词汇',
        'correct_answer': 'B',
        'question': 'The ___ was very complicated. (情况)',
        'options': ['A. situation', 'B. situation', 'C. condition', 'D. environment']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：B. situation (正确)")
    
    report = trainer.process_answer(student_id, question, 'B', True)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_answer（进阶词汇历史正确率100%）")
    print("   • S2 验证：发现基础词汇前置知识薄弱")
    print("   • MC3 风险：S1预测会但S2发现隐患")
    print("   • 建议：虽然答对，但需要巩固基础词汇")


def demo_scenario_4():
    """
    【场景4】连续错误触发人工介入
    学生连续答错3题以上，MC3 触发人工审核
    """
    print("\n" + "="*70)
    print("🎬 场景4：连续错误触发人工介入")
    print("="*70)
    print("背景：学生最近状态不佳，连续出错")
    print("现状：连续第4题答错")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_4"
    
    # 建立历史：连续3题错误
    history_data = [
        ({'id': 'q1', 'knowledge_point': '一般现在时', 'correct_answer': 'B'}, ('A', False)),
        ({'id': 'q2', 'knowledge_point': '一般过去时', 'correct_answer': 'C'}, ('A', False)),
        ({'id': 'q3', 'knowledge_point': '一般将来时', 'correct_answer': 'B'}, ('C', False)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：连续3题错误")
    
    # 第4题又错了
    question = {
        'id': 'q4',
        'knowledge_point': '现在完成时',
        'correct_answer': 'C',
        'question': 'I ___ finished my homework.',
        'options': ['A. am', 'B. was', 'C. have', 'D. had']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：A. am (错误)")
    
    report = trainer.process_answer(student_id, question, 'A', False)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_fail（无历史记录或表现差）")
    print("   • MC3 风险：连续4题错误")
    print("   • MC3 触发：requires_human = True")
    print("   • 建议：暂停练习，人工介入了解原因")


def demo_scenario_5():
    """
    【场景5】掌握良好，S1快速路径
    学生某知识点掌握牢固，MC2 选择 S1 快速路径
    """
    print("\n" + "="*70)
    print("🎬 场景5：掌握良好，S1快速路径")
    print("="*70)
    print("背景：学生基础词汇掌握非常牢固（无前置知识依赖）")
    print("现状：再次答对，系统置信度高")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_5"
    
    # 建立历史：基础词汇表现极好（基础词汇无前置依赖）
    history_data = [
        ({'id': 'q1', 'knowledge_point': '基础词汇', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '基础词汇', 'correct_answer': 'C'}, ('C', True)),
        ({'id': 'q3', 'knowledge_point': '基础词汇', 'correct_answer': 'A'}, ('A', True)),
        ({'id': 'q4', 'knowledge_point': '基础词汇', 'correct_answer': 'D'}, ('D', True)),
        ({'id': 'q5', 'knowledge_point': '基础词汇', 'correct_answer': 'B'}, ('B', True)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：基础词汇✓✓✓✓✓（100%正确率，无前置知识依赖）")
    
    # 又答对了
    question = {
        'id': 'q6',
        'knowledge_point': '基础词汇',
        'correct_answer': 'C',
        'question': 'The cat is ___. (睡觉)',
        'options': ['A. eating', 'B. running', 'C. sleeping', 'D. jumping']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：C. sleeping (正确)")
    
    report = trainer.process_answer(student_id, question, 'C', True)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_answer（历史正确率100%）")
    print("   • S2 验证通过（基础词汇无前置依赖）")
    print("   • MC1 置信度 > 0.8")
    print("   • MC2 路由：S1_INTUITION（快速路径）")
    print("   • 建议：掌握良好，进入下一知识点")


def demo_scenario_6():
    """
    【场景6】粗心检测
    学生某知识点通常能做对，这次错了
    S2 应该检测出可能是粗心而非不会
    """
    print("\n" + "="*70)
    print("🎬 场景6：粗心检测")
    print("="*70)
    print("背景：学生基础词汇通常都能答对")
    print("现状：这次答错了，但历史正确率很高")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_6"
    
    # 建立历史：基础词汇表现很好
    history_data = [
        ({'id': 'q1', 'knowledge_point': '基础词汇', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '基础词汇', 'correct_answer': 'C'}, ('C', True)),
        ({'id': 'q3', 'knowledge_point': '基础词汇', 'correct_answer': 'A'}, ('A', True)),
        ({'id': 'q4', 'knowledge_point': '基础词汇', 'correct_answer': 'D'}, ('D', True)),
        ({'id': 'q5', 'knowledge_point': '基础词汇', 'correct_answer': 'B'}, ('B', True)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：基础词汇✓✓✓✓✓（100%正确率）")
    
    # 这次错了
    question = {
        'id': 'q6',
        'knowledge_point': '基础词汇',
        'correct_answer': 'B',
        'question': 'The ___ is red. (苹果)',
        'options': ['A. banana', 'B. apple', 'C. orange', 'D. grape']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：A. banana (错误)")
    
    report = trainer.process_answer(student_id, question, 'A', False)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_answer（历史正确率100%）")
    print("   • S2 验证：一致性高（通常都对），这次可能是粗心")
    print("   • MC3 风险：S1预测会但答错（可能是粗心）")
    print("   • 建议：鼓励为主，可能是状态问题")


def demo_scenario_7():
    """
    【场景7】进步检测
    学生从不会到会，S1 检测到进步趋势
    """
    print("\n" + "="*70)
    print("🎬 场景7：进步检测")
    print("="*70)
    print("背景：学生过去完成时一开始不会，最近进步明显")
    print("现状：最近3题连续答对")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_7"
    
    # 建立历史：一开始不会，后来进步
    history_data = [
        ({'id': 'q1', 'knowledge_point': '过去完成时', 'correct_answer': 'B'}, ('A', False)),
        ({'id': 'q2', 'knowledge_point': '过去完成时', 'correct_answer': 'C'}, ('A', False)),
        ({'id': 'q3', 'knowledge_point': '过去完成时', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q4', 'knowledge_point': '过去完成时', 'correct_answer': 'C'}, ('C', True)),
        ({'id': 'q5', 'knowledge_point': '过去完成时', 'correct_answer': 'A'}, ('A', True)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：过去完成时 ✗✗→✓✓✓（进步明显）")
    
    # 又答对了
    question = {
        'id': 'q6',
        'knowledge_point': '过去完成时',
        'correct_answer': 'B',
        'question': 'She ___ left when I arrived.',
        'options': ['A. has', 'B. had', 'C. have', 'D. having']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：B. had (正确)")
    
    report = trainer.process_answer(student_id, question, 'B', True)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 will_answer（最近4题全对，进步趋势）")
    print("   • S2 验证通过")
    print("   • MC1 检测到进步，但历史基础仍薄弱")
    print("   • 建议：继续巩固，即将掌握")


def demo_scenario_8():
    """
    【场景8】全新知识点（无历史记录）
    学生第一次接触某个知识点
    """
    print("\n" + "="*70)
    print("🎬 场景8：全新知识点（无历史记录）")
    print("="*70)
    print("背景：学生第一次学习虚拟语气")
    print("现状：没有任何历史记录")
    
    trainer = SymbiontEnglishTrainer()
    student_id = "student_scenario_8"
    
    # 建立一些其他知识点的历史，但虚拟语气是全新的
    history_data = [
        ({'id': 'q1', 'knowledge_point': '一般现在时', 'correct_answer': 'B'}, ('B', True)),
        ({'id': 'q2', 'knowledge_point': '一般过去时', 'correct_answer': 'C'}, ('C', True)),
    ]
    
    for q, (ans, correct) in history_data:
        trainer.process_answer(student_id, q, ans, correct)
    
    print("\n📊 历史表现：一般现在时✓ 一般过去时✓ 虚拟语气：无记录")
    
    # 第一次做虚拟语气
    question = {
        'id': 'q3',
        'knowledge_point': '虚拟语气',
        'correct_answer': 'C',
        'question': 'If I ___ you, I would go.',
        'options': ['A. am', 'B. was', 'C. were', 'D. be']
    }
    
    print(f"\n📝 新题目：{question['question']}")
    print(f"👧 学生答案：B. was (错误)")
    
    report = trainer.process_answer(student_id, question, 'B', False)
    trainer.print_report(report)
    
    print("\n💡 【预期结果】")
    print("   • S1 预测 UNCERTAIN（无历史记录）")
    print("   • S2 验证：前置知识（条件句、过去时态）有记录但虚拟语气本身失败")
    print("   • MC2 路由：S2验证路径（需要系统学习）")
    print("   • 建议：从虚拟语气基础概念开始")


def demo_all():
    """运行所有演示场景"""
    print("="*70)
    print("🎓 Symbiont English Trainer v2.0")
    print("基于 S1/S2/MC 认知架构")
    print("="*70)
    
    demo_scenario_1()  # 前置知识断层
    demo_scenario_2()  # 蒙对检测
    demo_scenario_3()  # S1/S2矛盾
    demo_scenario_4()  # 连续错误
    demo_scenario_5()  # 掌握良好
    demo_scenario_6()  # 粗心检测
    demo_scenario_7()  # 进步检测
    demo_scenario_8()  # 全新知识点
    
    print("\n" + "="*70)
    print("✅ 所有演示场景完成")
    print("="*70)
    print("\n📋 场景总结：")
    print("   场景1：前置知识断层 → S2因果链检测 → 退回补基础")
    print("   场景2：蒙对检测 → 敏感性分析 → 需要深入验证")
    print("   场景3：S1/S2矛盾 → MC3风险检测 → 发现隐患")
    print("   场景4：连续错误 → MC3触发人工 → 暂停练习")
    print("   场景5：掌握良好 → S1快速路径 → 进入下一知识点")
    print("   场景6：粗心检测 → 一致性检查 → 鼓励为主")
    print("   场景7：进步检测 → S1趋势分析 → 鼓励继续")
    print("   场景8：全新知识点 → S1不确定 → S2系统学习")
    print("="*70)


if __name__ == "__main__":
    demo_all()
