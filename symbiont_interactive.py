#!/usr/bin/env python3
"""
Symbiont English Trainer - 交互式版本
真正可用的英语学习诊断系统

使用方法:
    python3 symbiont_interactive.py

功能:
    1. 学生注册/登录
    2. 自适应出题（基于S1/S2/MC三层架构）
    3. 实时诊断反馈
    4. 学习进度追踪
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum

# ============ 数据模型 ============

class ConfidenceLevel(Enum):
    HIGH = "high"      # > 0.7
    MEDIUM = "medium"  # 0.4 - 0.7
    LOW = "low"        # < 0.4

@dataclass
class Student:
    """学生档案"""
    id: str
    name: str
    grade: str  # 年级
    created_at: str
    total_questions: int = 0
    correct_count: int = 0
    
    def to_dict(self):
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)

@dataclass
class AnswerRecord:
    """答题记录"""
    question_id: str
    knowledge_point: str
    student_answer: str
    correct_answer: str
    is_correct: bool
    timestamp: str
    s1_prediction: str
    s2_verified: bool
    mc_confidence: float
    
    def to_dict(self):
        return asdict(self)

# ============ 知识图谱 ============

class KnowledgeGraph:
    """英语知识点依赖图谱"""
    
    GRAPH = {
        # 基础语法
        "一般现在时": {"前置": [], "难度": 1},
        "一般过去时": {"前置": ["一般现在时"], "难度": 2},
        "一般将来时": {"前置": ["一般现在时"], "难度": 2},
        "现在进行时": {"前置": ["一般现在时"], "难度": 2},
        "过去进行时": {"前置": ["一般过去时", "现在进行时"], "难度": 3},
        
        # 完成时态
        "现在完成时": {"前置": ["一般过去时", "过去分词"], "难度": 3},
        "过去完成时": {"前置": ["现在完成时", "一般过去时"], "难度": 4},
        "将来完成时": {"前置": ["一般将来时", "现在完成时"], "难度": 5},
        
        # 从句
        "宾语从句": {"前置": ["一般现在时", "一般过去时"], "难度": 3},
        "定语从句": {"前置": ["宾语从句", "关系代词"], "难度": 4},
        "状语从句": {"前置": ["一般现在时", "连词"], "难度": 3},
        "条件句": {"前置": ["一般现在时", "一般将来时"], "难度": 3},
        
        # 高级语法
        "虚拟语气": {"前置": ["条件句", "过去时态"], "难度": 5},
        "倒装句": {"前置": ["一般疑问句", "否定词"], "难度": 4},
        "强调句": {"前置": ["定语从句"], "难度": 4},
        "独立主格": {"前置": ["现在分词", "过去分词"], "难度": 5},
        
        # 词汇
        "基础词汇": {"前置": [], "难度": 1},
        "进阶词汇": {"前置": ["基础词汇"], "难度": 2},
        "学术词汇": {"前置": ["进阶词汇"], "难度": 3},
        
        # 词法
        "关系代词": {"前置": ["代词", "宾语从句"], "难度": 3},
        "过去分词": {"前置": ["一般过去时"], "难度": 2},
        "现在分词": {"前置": ["现在进行时"], "难度": 2},
        "连词": {"前置": [], "难度": 1},
        "代词": {"前置": [], "难度": 1},
        "否定词": {"前置": [], "难度": 1},
    }
    
    @classmethod
    def get_prerequisites(cls, knowledge_point: str) -> List[str]:
        """获取前置知识点"""
        if knowledge_point in cls.GRAPH:
            return cls.GRAPH[knowledge_point]["前置"]
        return []
    
    @classmethod
    def get_difficulty(cls, knowledge_point: str) -> int:
        """获取难度等级"""
        if knowledge_point in cls.GRAPH:
            return cls.GRAPH[knowledge_point]["难度"]
        return 3
    
    @classmethod
    def get_all_knowledge_points(cls) -> List[str]:
        """获取所有知识点"""
        return list(cls.GRAPH.keys())

# ============ 题库 ============

class QuestionBank:
    """英语题目库"""
    
    QUESTIONS = {
        "一般现在时": [
            {
                "id": "gp1_001",
                "question": "She ___ to school every day.",
                "options": ["A. go", "B. goes", "C. going", "D. gone"],
                "answer": "B",
                "explanation": "第三人称单数用 goes"
            },
            {
                "id": "gp1_002",
                "question": "I ___ coffee in the morning.",
                "options": ["A. drink", "B. drinks", "C. drinking", "D. drunk"],
                "answer": "A",
                "explanation": "第一人称用动词原形 drink"
            },
        ],
        "一般过去时": [
            {
                "id": "gp2_001",
                "question": "Yesterday, I ___ to the park.",
                "options": ["A. go", "B. goes", "C. went", "D. gone"],
                "answer": "C",
                "explanation": "yesterday 表示过去，用 go 的过去式 went"
            },
            {
                "id": "gp2_002",
                "question": "She ___ a book last night.",
                "options": ["A. read", "B. reads", "C. reading", "D. to read"],
                "answer": "A",
                "explanation": "last night 表示过去，用过去式 read（发音/red/）"
            },
        ],
        "现在完成时": [
            {
                "id": "gp3_001",
                "question": "I ___ lived here for 10 years.",
                "options": ["A. am", "B. is", "C. has", "D. have"],
                "answer": "D",
                "explanation": "for + 时间段用现在完成时，第一人称用 have"
            },
            {
                "id": "gp3_002",
                "question": "She ___ finished her homework.",
                "options": ["A. have", "B. has", "C. is", "D. are"],
                "answer": "B",
                "explanation": "第三人称单数用 has + 过去分词"
            },
        ],
        "过去完成时": [
            {
                "id": "gp4_001",
                "question": "She ___ left when I arrived.",
                "options": ["A. has", "B. had", "C. have", "D. having"],
                "answer": "B",
                "explanation": "过去的过去用过去完成时 had + 过去分词"
            },
            {
                "id": "gp4_002",
                "question": "By 5 o'clock, they ___ finished the work.",
                "options": ["A. have", "B. has", "C. had", "D. were"],
                "answer": "C",
                "explanation": "by + 过去时间点用过去完成时"
            },
        ],
        "宾语从句": [
            {
                "id": "nc1_001",
                "question": "I know ___ he is honest.",
                "options": ["A. that", "B. what", "C. which", "D. who"],
                "answer": "A",
                "explanation": "陈述句作宾语从句用 that 引导"
            },
            {
                "id": "nc1_002",
                "question": "Can you tell me ___ he lives?",
                "options": ["A. that", "B. what", "C. where", "D. which"],
                "answer": "C",
                "explanation": "询问地点用 where 引导宾语从句"
            },
        ],
        "定语从句": [
            {
                "id": "nc2_001",
                "question": "This is the book ___ I bought yesterday.",
                "options": ["A. who", "B. whom", "C. which", "D. what"],
                "answer": "C",
                "explanation": "先行词是物（book），用 which 或 that"
            },
            {
                "id": "nc2_002",
                "question": "The man ___ is talking to Mary is my teacher.",
                "options": ["A. who", "B. which", "C. what", "D. whom"],
                "answer": "A",
                "explanation": "先行词是人且在从句中作主语，用 who"
            },
        ],
        "虚拟语气": [
            {
                "id": "adv1_001",
                "question": "If I ___ you, I would go.",
                "options": ["A. am", "B. was", "C. were", "D. be"],
                "answer": "C",
                "explanation": "与现在事实相反的虚拟语气，be动词一律用 were"
            },
            {
                "id": "adv1_002",
                "question": "I wish I ___ taller.",
                "options": ["A. am", "B. was", "C. were", "D. be"],
                "answer": "C",
                "explanation": "wish 后的宾语从句用虚拟语气，be 用 were"
            },
        ],
        "基础词汇": [
            {
                "id": "voc1_001",
                "question": "The ___ is shining brightly.",
                "options": ["A. moon", "B. sun", "C. star", "D. cloud"],
                "answer": "B",
                "explanation": "shining brightly（明亮地照耀）通常指 sun（太阳）"
            },
            {
                "id": "voc1_002",
                "question": "I drink a glass of ___ every morning.",
                "options": ["A. water", "B. book", "C. chair", "D. door"],
                "answer": "A",
                "explanation": "drink（喝）搭配 water（水）"
            },
        ],
        "进阶词汇": [
            {
                "id": "voc2_001",
                "question": "The ___ was very complicated.",
                "options": ["A. situation", "B. table", "C. pen", "D. chair"],
                "answer": "A",
                "explanation": "complicated（复杂的）修饰 situation（情况）"
            },
            {
                "id": "voc2_002",
                "question": "We need to ___ this problem immediately.",
                "options": ["A. solve", "B. table", "C. chair", "D. door"],
                "answer": "A",
                "explanation": "solve（解决）搭配 problem（问题）"
            },
        ],
        "关系代词": [
            {
                "id": "pro1_001",
                "question": "___ is your favorite teacher?",
                "options": ["A. Who", "B. Which", "C. What", "D. Whose"],
                "answer": "A",
                "explanation": "询问人用 Who"
            },
            {
                "id": "pro1_002",
                "question": "___ book is this?",
                "options": ["A. Who", "B. Which", "C. What", "D. Whose"],
                "answer": "D",
                "explanation": "询问所属关系用 Whose（谁的）"
            },
        ],
        "条件句": [
            {
                "id": "cond1_001",
                "question": "If it rains, I ___ at home.",
                "options": ["A. stay", "B. will stay", "C. stayed", "D. staying"],
                "answer": "B",
                "explanation": "条件句：if从句用现在时，主句用将来时 will stay"
            },
            {
                "id": "cond1_002",
                "question": "___ you study hard, you will pass.",
                "options": ["A. If", "B. Unless", "C. Because", "D. Although"],
                "answer": "A",
                "explanation": "表示条件用 If（如果）"
            },
        ],
    }
    
    @classmethod
    def get_question(cls, knowledge_point: str, index: int = 0) -> Optional[Dict]:
        """获取指定知识点的题目"""
        if knowledge_point in cls.QUESTIONS:
            questions = cls.QUESTIONS[knowledge_point]
            if index < len(questions):
                return questions[index]
        return None
    
    @classmethod
    def get_random_question(cls, knowledge_point: str) -> Optional[Dict]:
        """随机获取一道题目"""
        import random
        if knowledge_point in cls.QUESTIONS:
            return random.choice(cls.QUESTIONS[knowledge_point])
        return None
    
    @classmethod
    def get_all_questions(cls, knowledge_point: str) -> List[Dict]:
        """获取知识点的所有题目"""
        return cls.QUESTIONS.get(knowledge_point, [])

# ============ S1/S2/MC 引擎 ============

class S1IntuitionEngine:
    """S1 直觉层 - 基于历史模式快速预测"""
    
    def predict(self, student_id: str, knowledge_point: str, history: List[AnswerRecord]) -> Dict:
        """基于历史表现进行直觉预测"""
        # 筛选相关历史
        relevant = [h for h in history if h.knowledge_point == knowledge_point]
        
        if not relevant:
            return {
                "prediction": "uncertain",
                "confidence": 0.5,
                "reasoning": "无历史记录，无法预测"
            }
        
        # 计算正确率
        total = len(relevant)
        correct = sum(1 for r in relevant if r.is_correct)
        accuracy = correct / total
        
        # 计算最近趋势（最近3题）
        recent = relevant[-3:]
        recent_correct = sum(1 for r in recent if r.is_correct)
        recent_accuracy = recent_correct / len(recent)
        
        # 预测逻辑
        if accuracy >= 0.8 and recent_accuracy >= 0.8:
            prediction = "will_answer"
            confidence = 0.7 + (accuracy - 0.8) * 0.5
        elif accuracy <= 0.3 and recent_accuracy <= 0.3:
            prediction = "will_fail"
            confidence = 0.7 + (0.3 - accuracy) * 0.5
        else:
            prediction = "uncertain"
            confidence = 0.5
        
        return {
            "prediction": prediction,
            "confidence": min(confidence, 0.95),
            "accuracy": accuracy,
            "recent_accuracy": recent_accuracy,
            "reasoning": f"历史正确率{accuracy:.0%}，最近{recent_accuracy:.0%}"
        }

class S2VerificationEngine:
    """S2 验证层 - 基于知识图谱的因果推理"""
    
    def __init__(self):
        self.kg = KnowledgeGraph()
    
    def verify(self, student_id: str, knowledge_point: str, 
               is_correct: bool, history: List[AnswerRecord]) -> Dict:
        """因果推理验证"""
        # 获取前置知识掌握情况
        prerequisites = self.kg.get_prerequisites(knowledge_point)
        prereq_status = {}
        
        for prereq in prerequisites:
            prereq_history = [h for h in history if h.knowledge_point == prereq]
            if prereq_history:
                accuracy = sum(1 for h in prereq_history if h.is_correct) / len(prereq_history)
                prereq_status[prereq] = accuracy
            else:
                prereq_status[prereq] = None  # 未学习
        
        # 检查是否所有前置知识都掌握良好
        all_prereq_mastered = all(
            status is not None and status >= 0.7 
            for status in prereq_status.values()
        )
        
        # 敏感性分析：变式题表现
        kp_history = [h for h in history if h.knowledge_point == knowledge_point]
        if len(kp_history) >= 2:
            recent_pattern = [h.is_correct for h in kp_history[-3:]]
            sensitivity = 1.0 if len(set(recent_pattern)) > 1 else 0.3
        else:
            sensitivity = 0.5
        
        # 一致性检查
        if kp_history:
            consistency = sum(1 for h in kp_history if h.is_correct) / len(kp_history)
        else:
            consistency = 0.5
        
        # 确定根因
        root_cause = None
        if not is_correct:
            for prereq, status in prereq_status.items():
                if status is None or status < 0.5:
                    root_cause = f"前置知识薄弱: {prereq}"
                    break
        
        return {
            "verified": is_correct and all_prereq_mastered,
            "prerequisites": prereq_status,
            "all_prereq_mastered": all_prereq_mastered,
            "root_cause": root_cause,
            "sensitivity": sensitivity,
            "consistency": consistency,
            "causal_chain": " → ".join(prerequisites + [knowledge_point]) if prerequisites else knowledge_point
        }

class MC1ConfidenceEvaluator:
    """MC1 置信度评估器"""
    
    def evaluate(self, s1_result: Dict, s2_result: Dict) -> Dict:
        """四因素加权评估"""
        # 权重
        w_s2 = 0.35
        w_s1 = 0.30
        w_pattern = 0.20
        w_consistency = 0.15
        
        # S2验证分数
        s2_score = 0.8 if s2_result["verified"] else 0.3
        if s2_result["root_cause"]:
            s2_score -= 0.3
        
        # S1预测分数
        s1_confidence = s1_result["confidence"]
        if s1_result["prediction"] == "will_answer":
            s1_score = s1_confidence
        elif s1_result["prediction"] == "will_fail":
            s1_score = 1 - s1_confidence
        else:
            s1_score = 0.5
        
        # 模式匹配分数
        pattern_score = s2_result["sensitivity"]
        
        # 一致性分数
        consistency_score = s2_result["consistency"]
        
        # 综合置信度
        overall = (w_s2 * s2_score + 
                  w_s1 * s1_score + 
                  w_pattern * pattern_score + 
                  w_consistency * consistency_score)
        
        # 检测偏误
        bias = None
        if s1_result["prediction"] == "will_answer" and not s2_result["verified"]:
            bias = "s1_overconfidence"
        elif s1_result["prediction"] == "uncertain" and s2_result["verified"]:
            bias = "s1_underconfidence"
        
        return {
            "overall_confidence": overall,
            "s2_score": s2_score,
            "s1_score": s1_score,
            "pattern_score": pattern_score,
            "consistency_score": consistency_score,
            "detected_bias": bias,
            "level": (ConfidenceLevel.HIGH if overall > 0.7 
                     else ConfidenceLevel.LOW if overall < 0.4 
                     else ConfidenceLevel.MEDIUM)
        }

class MC2Router:
    """MC2 路由决策器"""
    
    def route(self, mc1_result: Dict, s2_result: Dict) -> Dict:
        """决定走 S1/S2/S0 哪条路径"""
        confidence = mc1_result["overall_confidence"]
        bias = mc1_result["detected_bias"]
        
        if confidence < 0.3 or bias == "s1_overconfidence":
            return {
                "path": "s0",
                "action": "人工介入",
                "reason": "置信度过低或检测到过度自信"
            }
        elif confidence > 0.7 and not bias:
            return {
                "path": "s1",
                "action": "快速推进",
                "reason": "高置信度，走直觉路径"
            }
        else:
            return {
                "path": "s2",
                "action": "深度验证",
                "reason": "需要因果验证确保理解"
            }

class MC3RiskDetector:
    """MC3 风险检测器"""
    
    def detect(self, student_id: str, knowledge_point: str, 
               is_correct: bool, history: List[AnswerRecord],
               s1_result: Dict, s2_result: Dict) -> Dict:
        """检测学习风险"""
        risks = []
        risk_score = 0.0
        
        # 检查连续错误
        recent = [h for h in history if h.knowledge_point == knowledge_point][-5:]
        if len(recent) >= 3:
            consecutive_wrong = 0
            for r in reversed(recent):
                if not r.is_correct:
                    consecutive_wrong += 1
                else:
                    break
            if consecutive_wrong >= 3:
                risks.append(f"连续{consecutive_wrong}题错误")
                risk_score += 0.3
        
        # 检查知识点断层
        if s2_result["root_cause"]:
            risks.append("知识点断层")
            risk_score += 0.2
        
        # 检查S1/S2矛盾
        if (s1_result["prediction"] == "will_answer" and not is_correct) or \
           (s1_result["prediction"] == "will_fail" and is_correct):
            risks.append("预测与实际不符")
            risk_score += 0.15
        
        # 检查系统置信度
        if len(recent) >= 3:
            recent_confidence = sum(r.mc_confidence for r in recent[-3:]) / 3
            if recent_confidence < 0.3:
                risks.append("系统置信度低")
                risk_score += 0.2
        
        return {
            "risk_score": min(risk_score, 1.0),
            "risks": risks,
            "need_intervention": risk_score >= 0.5,
            "recommendation": ("暂停练习，人工诊断" if risk_score >= 0.5 
                             else "加强练习" if risk_score >= 0.3 
                             else "继续学习")
        }

# ============ 数据存储 ============

class DataStore:
    """JSON文件数据存储"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = os.path.join(os.path.dirname(__file__), data_dir)
        os.makedirs(self.data_dir, exist_ok=True)
    
    def _student_file(self, student_id: str) -> str:
        return os.path.join(self.data_dir, f"{student_id}.json")
    
    def save_student(self, student: Student):
        """保存学生信息"""
        data = {
            "student": student.to_dict(),
            "history": []
        }
        filepath = self._student_file(student.id)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_student(self, student_id: str) -> Optional[Student]:
        """加载学生信息"""
        filepath = self._student_file(student_id)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return Student.from_dict(data["student"])
        return None
    
    def add_answer(self, student_id: str, record: AnswerRecord):
        """添加答题记录"""
        filepath = self._student_file(student_id)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            data["history"].append(record.to_dict())
            data["student"]["total_questions"] += 1
            if record.is_correct:
                data["student"]["correct_count"] += 1
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_history(self, student_id: str) -> List[AnswerRecord]:
        """获取答题历史"""
        filepath = self._student_file(student_id)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [AnswerRecord(**r) for r in data["history"]]
        return []
    
    def list_students(self) -> List[str]:
        """列出所有学生ID"""
        students = []
        if os.path.exists(self.data_dir):
            for f in os.listdir(self.data_dir):
                if f.endswith('.json'):
                    students.append(f[:-5])
        return students

# ============ 主系统 ============

class SymbiontEnglishTrainer:
    """Symbiont英语训练器主类"""
    
    def __init__(self):
        self.s1 = S1IntuitionEngine()
        self.s2 = S2VerificationEngine()
        self.mc1 = MC1ConfidenceEvaluator()
        self.mc2 = MC2Router()
        self.mc3 = MC3RiskDetector()
        self.store = DataStore()
        self.kg = KnowledgeGraph()
        self.qb = QuestionBank()
    
    def register_student(self, name: str, grade: str) -> Student:
        """注册新学生"""
        student_id = f"stu_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        student = Student(
            id=student_id,
            name=name,
            grade=grade,
            created_at=datetime.now().isoformat()
        )
        self.store.save_student(student)
        return student
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """获取学生信息"""
        return self.store.load_student(student_id)
    
    def select_question(self, student_id: str) -> Optional[Dict]:
        """自适应选题"""
        history = self.store.get_history(student_id)
        
        # 获取所有知识点
        all_kp = self.kg.get_all_knowledge_points()
        
        # 筛选有题目的知识点
        available_kp = [kp for kp in all_kp if self.qb.get_all_questions(kp)]
        
        if not available_kp:
            return None
        
        # 优先选择未学习或薄弱的知识点
        kp_scores = []
        for kp in available_kp:
            kp_history = [h for h in history if h.knowledge_point == kp]
            if not kp_history:
                # 未学习，优先级高
                score = 1.0
            else:
                # 根据正确率计算优先级
                accuracy = sum(1 for h in kp_history if h.is_correct) / len(kp_history)
                score = 1.0 - accuracy  # 正确率越低，优先级越高
            kp_scores.append((kp, score))
        
        # 按优先级排序
        kp_scores.sort(key=lambda x: x[1], reverse=True)
        
        # 选择优先级最高的知识点
        selected_kp = kp_scores[0][0]
        
        # 获取该知识点的题目
        questions = self.qb.get_all_questions(selected_kp)
        if not questions:
            return None
        
        # 选择该学生没做过的题目
        answered_ids = {h.question_id for h in history}
        for q in questions:
            if q["id"] not in answered_ids:
                return {**q, "knowledge_point": selected_kp}
        
        # 如果都做过，随机返回一道
        import random
        q = random.choice(questions)
        return {**q, "knowledge_point": selected_kp}
    
    def process_answer(self, student_id: str, question: Dict, 
                      student_answer: str) -> Dict:
        """处理学生答案，返回完整诊断报告"""
        # 获取历史
        history = self.store.get_history(student_id)
        
        # 判断对错
        is_correct = student_answer.upper() == question["answer"].upper()
        knowledge_point = question["knowledge_point"]
        
        # S1 预测
        s1_result = self.s1.predict(student_id, knowledge_point, history)
        
        # S2 验证
        s2_result = self.s2.verify(student_id, knowledge_point, is_correct, history)
        
        # MC1 评估
        mc1_result = self.mc1.evaluate(s1_result, s2_result)
        
        # MC2 路由
        mc2_result = self.mc2.route(mc1_result, s2_result)
        
        # 记录答案（包含MC1置信度）
        record = AnswerRecord(
            question_id=question["id"],
            knowledge_point=knowledge_point,
            student_answer=student_answer,
            correct_answer=question["answer"],
            is_correct=is_correct,
            timestamp=datetime.now().isoformat(),
            s1_prediction=s1_result["prediction"],
            s2_verified=s2_result["verified"],
            mc_confidence=mc1_result["overall_confidence"]
        )
        self.store.add_answer(student_id, record)
        
        # 重新获取历史（包含刚才的记录）
        history = self.store.get_history(student_id)
        
        # MC3 风险检测
        mc3_result = self.mc3.detect(student_id, knowledge_point, is_correct, 
                                     history, s1_result, s2_result)
        
        return {
            "is_correct": is_correct,
            "correct_answer": question["answer"],
            "explanation": question.get("explanation", ""),
            "knowledge_point": knowledge_point,
            "s1": s1_result,
            "s2": s2_result,
            "mc1": mc1_result,
            "mc2": mc2_result,
            "mc3": mc3_result,
            "learning_path": self._generate_learning_path(s2_result, knowledge_point, is_correct, mc1_result["overall_confidence"])
        }
    
    def _generate_learning_path(self, s2_result: Dict, current_kp: str, is_correct: bool, mc1_confidence: float) -> str:
        """生成学习路径建议"""
        # 首先检查是否答错
        if not is_correct:
            if s2_result["root_cause"]:
                # 有前置知识薄弱
                prereq = s2_result["root_cause"].replace("前置知识薄弱: ", "")
                return f"答错了！建议先复习【{prereq}】，再学习【{current_kp}】"
            elif not s2_result["all_prereq_mastered"]:
                # 前置知识未完全掌握
                unmastered = [k for k, v in s2_result["prerequisites"].items() 
                             if v is None or v < 0.7]
                if unmastered:
                    return f"答错了！建议巩固前置知识：{', '.join(unmastered[:2])}"
            else:
                # 前置知识都掌握了但还是错了
                return f"答错了！建议重新学习【{current_kp}】的核心概念"
        
        # 答对了的情况
        if s2_result["root_cause"]:
            # 虽然答对了但S2发现前置知识有漏洞
            prereq = s2_result["root_cause"].replace("前置知识薄弱: ", "")
            return f"答对了但基础不牢，建议复习【{prereq}】巩固基础"
        elif mc1_confidence < 0.6:
            return f"答对了但置信度较低，建议多做【{current_kp}】练习"
        
        return f"【{current_kp}】掌握良好，可以继续学习新知识"
    
    def get_statistics(self, student_id: str) -> Dict:
        """获取学习统计"""
        student = self.store.load_student(student_id)
        history = self.store.get_history(student_id)
        
        if not student:
            return {}
        
        # 按知识点统计
        kp_stats = {}
        for record in history:
            kp = record.knowledge_point
            if kp not in kp_stats:
                kp_stats[kp] = {"total": 0, "correct": 0}
            kp_stats[kp]["total"] += 1
            if record.is_correct:
                kp_stats[kp]["correct"] += 1
        
        # 计算每个知识点的正确率
        for kp in kp_stats:
            kp_stats[kp]["accuracy"] = (kp_stats[kp]["correct"] / kp_stats[kp]["total"])
        
        return {
            "student": student,
            "total_questions": student.total_questions,
            "correct_count": student.correct_count,
            "overall_accuracy": (student.correct_count / student.total_questions 
                               if student.total_questions > 0 else 0),
            "knowledge_point_stats": kp_stats
        }

# ============ 交互式界面 ============

def print_header():
    """打印标题"""
    print("\n" + "="*60)
    print("🎓 Symbiont English Trainer - 智能英语学习系统")
    print("基于 S1/S2/MC 三层认知架构")
    print("="*60)

def print_menu():
    """打印主菜单"""
    print("\n📋 主菜单:")
    print("   1. 📝 注册新学生")
    print("   2. 🎯 开始练习")
    print("   3. 📊 查看学习报告")
    print("   4. 👥 学生列表")
    print("   5. ❌ 退出")
    print("-"*60)

def register_student_flow(trainer: SymbiontEnglishTrainer) -> str:
    """注册学生流程"""
    print("\n📝 注册新学生")
    print("-"*40)
    
    name = input("请输入学生姓名: ").strip()
    if not name:
        print("❌ 姓名不能为空")
        return None
    
    print("\n选择年级:")
    grades = ["初一", "初二", "初三", "高一", "高二", "高三"]
    for i, g in enumerate(grades, 1):
        print(f"   {i}. {g}")
    
    try:
        grade_idx = int(input("请输入年级编号: ")) - 1
        grade = grades[grade_idx] if 0 <= grade_idx < len(grades) else "初一"
    except:
        grade = "初一"
    
    student = trainer.register_student(name, grade)
    print(f"\n✅ 注册成功！")
    print(f"   学生ID: {student.id}")
    print(f"   姓名: {student.name}")
    print(f"   年级: {student.grade}")
    
    return student.id

def practice_flow(trainer: SymbiontEnglishTrainer, student_id: str = None):
    """练习流程"""
    if not student_id:
        student_id = input("请输入学生ID: ").strip()
    
    student = trainer.get_student(student_id)
    if not student:
        print("❌ 学生不存在，请先注册")
        return
    
    print(f"\n🎯 开始练习 - {student.name} ({student.grade})")
    print("输入 'q' 退出练习\n")
    
    while True:
        # 选题
        question = trainer.select_question(student_id)
        if not question:
            print("🎉 暂时没有新题目了！")
            break
        
        # 显示题目
        print(f"\n【{question['knowledge_point']}】")
        print(f"题目: {question['question']}")
        for opt in question['options']:
            print(f"   {opt}")
        
        # 获取答案
        answer = input("\n你的答案 (A/B/C/D): ").strip().upper()
        if answer == 'Q':
            break
        
        if answer not in ['A', 'B', 'C', 'D']:
            print("⚠️ 请输入 A/B/C/D")
            continue
        
        # 处理答案
        report = trainer.process_answer(student_id, question, answer)
        
        # 显示结果
        if report['is_correct']:
            print("\n✅ 回答正确！")
        else:
            print(f"\n❌ 回答错误")
            print(f"   正确答案: {report['correct_answer']}")
        
        print(f"   解析: {report['explanation']}")
        
        # 显示Symbiont诊断
        print(f"\n📊 Symbiont 诊断:")
        print(f"   S1 预测: {report['s1']['prediction']} (置信度: {report['s1']['confidence']:.2f})")
        print(f"   S2 验证: {'通过' if report['s2']['verified'] else '未通过'}")
        if report['s2']['root_cause']:
            print(f"   根因分析: {report['s2']['root_cause']}")
        print(f"   MC1 置信度: {report['mc1']['overall_confidence']:.2f}")
        print(f"   MC2 决策: {report['mc2']['action']}")
        
        if report['mc3']['risks']:
            print(f"   ⚠️ 风险提示: {', '.join(report['mc3']['risks'])}")
        
        print(f"\n💡 学习建议: {report['learning_path']}")
        print("-"*60)

def show_report(trainer: SymbiontEnglishTrainer):
    """显示学习报告"""
    student_id = input("请输入学生ID: ").strip()
    
    stats = trainer.get_statistics(student_id)
    if not stats:
        print("❌ 学生不存在或暂无数据")
        return
    
    student = stats['student']
    print(f"\n📊 {student.name} 的学习报告")
    print("="*60)
    print(f"基本信息:")
    print(f"   年级: {student.grade}")
    print(f"   注册时间: {student.created_at[:10]}")
    print(f"\n总体表现:")
    print(f"   总题数: {stats['total_questions']}")
    print(f"   正确数: {stats['correct_count']}")
    print(f"   正确率: {stats['overall_accuracy']:.1%}")
    
    if stats['knowledge_point_stats']:
        print(f"\n知识点掌握情况:")
        for kp, s in sorted(stats['knowledge_point_stats'].items(), 
                           key=lambda x: x[1]['accuracy']):
            bar = "█" * int(s['accuracy'] * 10) + "░" * (10 - int(s['accuracy'] * 10))
            status = "🟢" if s['accuracy'] >= 0.8 else "🟡" if s['accuracy'] >= 0.5 else "🔴"
            print(f"   {status} {kp:12s} [{bar}] {s['accuracy']:.0%} ({s['correct']}/{s['total']})")
    
    print("="*60)

def list_students(trainer: SymbiontEnglishTrainer):
    """列出所有学生"""
    students = trainer.store.list_students()
    
    if not students:
        print("\n暂无注册学生")
        return
    
    print("\n👥 学生列表:")
    print("-"*60)
    for sid in students:
        student = trainer.get_student(sid)
        if student:
            accuracy = (student.correct_count / student.total_questions 
                       if student.total_questions > 0 else 0)
            print(f"   {student.name:8s} | {student.grade} | "
                  f"正确率: {accuracy:.0%} | ID: {sid}")
    print("-"*60)

def main():
    """主程序"""
    trainer = SymbiontEnglishTrainer()
    
    print_header()
    
    while True:
        print_menu()
        choice = input("请选择操作 (1-5): ").strip()
        
        if choice == '1':
            register_student_flow(trainer)
        elif choice == '2':
            practice_flow(trainer)
        elif choice == '3':
            show_report(trainer)
        elif choice == '4':
            list_students(trainer)
        elif choice == '5':
            print("\n👋 再见！")
            break
        else:
            print("⚠️ 无效选择，请重新输入")

def demo_mode():
    """演示模式 - 自动运行示例"""
    trainer = SymbiontEnglishTrainer()
    
    print("\n" + "="*60)
    print("🎬 Symbiont 交互式演示模式")
    print("="*60)
    
    # 1. 注册学生
    print("\n[步骤1] 注册新学生")
    print("-"*40)
    student = trainer.register_student("小明", "初一")
    print(f"✅ 学生注册成功: {student.name} ({student.grade})")
    print(f"   学生ID: {student.id}")
    
    # 2. 模拟答题过程
    print("\n[步骤2] 模拟答题过程")
    print("-"*40)
    
    # 准备几道题目
    test_questions = [
        # 先做对几道基础题
        {"q": trainer.qb.get_question("一般现在时", 0), "ans": "B", "desc": "一般现在时 - 正确答案"},
        {"q": trainer.qb.get_question("一般过去时", 0), "ans": "C", "desc": "一般过去时 - 正确答案"},
        
        # 然后挑战定语从句（前置知识不足，应该失败）
        {"q": trainer.qb.get_question("定语从句", 0), "ans": "A", "desc": "定语从句 - 错误答案(who)"},
        {"q": trainer.qb.get_question("定语从句", 1), "ans": "B", "desc": "定语从句 - 错误答案(which)"},
        
        # 再试一次定语从句（还是错）
        {"q": trainer.qb.get_question("定语从句", 0), "ans": "A", "desc": "定语从句 - 再次错误"},
    ]
    
    for i, test in enumerate(test_questions, 1):
        q_raw = test["q"]
        ans = test["ans"]
        desc = test["desc"]
        
        # 添加knowledge_point到题目
        kp = desc.split(" - ")[0]
        q = {**q_raw, "knowledge_point": kp}
        
        print(f"\n--- 第{i}题 ---")
        print(f"知识点: {kp}")
        print(f"题目: {q['question']}")
        print(f"学生答案: {ans} ({desc})")
        
        report = trainer.process_answer(student.id, q, ans)
        
        # 显示诊断摘要
        print(f"\n📊 诊断结果:")
        print(f"   对错: {'✅ 正确' if report['is_correct'] else '❌ 错误'}")
        print(f"   S1预测: {report['s1']['prediction']}")
        print(f"   S2验证: {'通过' if report['s2']['verified'] else '未通过'}")
        if report['s2']['root_cause']:
            print(f"   🔍 根因: {report['s2']['root_cause']}")
        print(f"   MC1置信度: {report['mc1']['overall_confidence']:.2f}")
        print(f"   MC2决策: {report['mc2']['action']}")
        if report['mc3']['need_intervention']:
            print(f"   🚨 MC3警告: 需要人工介入！")
        print(f"   💡 建议: {report['learning_path']}")
    
    # 3. 查看学习报告
    print("\n" + "="*60)
    print("[步骤3] 学习报告")
    print("="*60)
    
    stats = trainer.get_statistics(student.id)
    print(f"\n学生: {stats['student'].name}")
    print(f"总题数: {stats['total_questions']}")
    print(f"正确数: {stats['correct_count']}")
    print(f"正确率: {stats['overall_accuracy']:.1%}")
    
    print(f"\n知识点掌握情况:")
    for kp, s in sorted(stats['knowledge_point_stats'].items(), 
                       key=lambda x: x[1]['accuracy']):
        bar = "█" * int(s['accuracy'] * 10) + "░" * (10 - int(s['accuracy'] * 10))
        status = "🟢" if s['accuracy'] >= 0.8 else "🟡" if s['accuracy'] >= 0.5 else "🔴"
        print(f"   {status} {kp:12s} [{bar}] {s['accuracy']:.0%}")
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("\n使用说明:")
    print("   直接运行: python3 symbiont_interactive.py")
    print("   进入交互式菜单，可以:")
    print("   1. 注册新学生")
    print("   2. 开始自适应练习")
    print("   3. 查看学习报告")
    print("   4. 查看学生列表")
    print("="*60)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_mode()
    else:
        main()
