# Symbiont 英语学习工具 v3.0 框架设计文档

> 基于七层认知架构的个性化单词记忆系统
> 
> **核心思想：认知不是你知道什么，而是你知道你不知道什么——在边界上持续学习**

---

## 一、理论基础

### 1.1 核心认知科学理论

| 理论 | 提出者 | 核心观点 | 在本系统中的体现 |
|:---|:---|:---|:---|
| **元认知理论 (Metacognition)** | Flavell (1979) | "对认知的认知"——意识到自己的思维过程 | S1/S2/MC 三层架构就是元认知的具体实现 |
| **双过程理论 (Dual Process)** | Kahneman | 系统1（直觉/快速）vs 系统2（推理/缓慢） | S1快速提取记忆状态，S2深度分析错误模式 |
| **刻意练习 (Deliberate Practice)** | Ericsson | 在"学习区"（舒适区边缘）练习最有效 | MC1判断边界，决定哪些词需要复习 |
| **贝叶斯学习** | Bayes | 先验概率 → 观测数据 → 后验概率 | 预测 → 测试 → 更新模型 |
| **OODA循环** | Boyd | 观察→定向→决策→行动 | S1→MC1→S2→Judgement→Test |
| **二阶控制论** | von Foerster | 系统观察自己如何控制环境 | 系统追踪自身预测准确度，发现并修正偏差 |
| **生成论 (Enaction)** | Varela | 认知不是表征世界，而是与世界共同生成 | 系统与闺女的学习过程共同演化 |

### 1.2 认知边界理论

> **"认知不是你知道的事情，而是你知道的边界。"**

**传统系统的问题：**
- 只记录"对/错"结果
- 系统不知道自己"不知道什么"
- 无法自我改进

**Symbiont 的突破：**
```
系统明确知道自己的边界：
├── S1知道记忆状态，但不知道"为什么"会hesitant → 边界交给S2
├── S2知道错误模式，但不知道"这次会不会错" → 边界交给Test验证
├── MC1知道"需要复习"，但不知道"复习有没有用" → 边界交给Skill迭代
└── 整个系统在预测-验证-修正的循环中持续学习
```

**双循环学习架构：**
```
内循环：闺女学英语
    单词 → 测试 → 错误 → 纠正 → 掌握
    
外循环：系统学闺女（元认知层）
    预测 → 验证 → 发现偏差 → 修正模型 → 更准的预测
```

---

## 二、架构总览

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           用户交互层 (UI)                                │
│                  （答题界面 / 学习报告 / 进度可视化）                      │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │ Judgement   │  │ Experience  │  │    Skill    │  │  Knowledge  │    │
│  │   判断层    │  │   经验层    │  │   技能层    │  │   知识层    │    │
│  │  复习习题集  │  │  错误模式题库 │  │  算法策略   │  │  单词认知表  │    │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘    │
│         ▲                ▲                ▲                ▲          │
│         │                │                │                │          │
│         └────────────────┴────────────────┴────────────────┘          │
│                              S1/S2/MC 层                               │
│                    （记忆提取 / 错误分析 / 元认知控制）                    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 二、Knowledge 知识层

### 2.1 单词认知表结构

```yaml
WordCognitionRecord:
  # 基础信息
  word: string                    # 英文单词
  meaning: string                 # 中文释义
  phonetic: string               # 音标 /'nesəsəri/
  part_of_speech: string         # 词性 n./v./adj./adv.
  
  # 分类标签
  grade_level: string            # 年级: 初一/初二/初三
  word_type: enum                # 类型: 核心词汇 / 中考常考 / 拓展词汇
  topic_tags: [string]           # 话题: [家庭, 学校, 食物, 动物...]
  
  # 掌握程度评分 (0-100)
  mastery_score: float           # 综合掌握分数
  mastery_level: enum            # 等级: 陌生/初识/熟悉/掌握/精通
  
  # 18种错误模式记录
  error_patterns:
    - pattern_id: string         # 错误模式ID (如: SP_02)
      pattern_name: string       # 模式名称 (如: 漏写字母)
      count: int                 # 出现次数
      first_occurred: date       # 首次出现
      last_occurred: date        # 最后出现
      
  # 学习历史
  learning_history:
    first_seen: date             # 首次学习时间
    last_review: date            # 最后复习时间
    review_count: int            # 复习次数
    correct_count: int           # 正确次数
    wrong_count: int             # 错误次数
    streak_correct: int          # 连续正确次数
    streak_wrong: int            # 连续错误次数
    
  # 记忆曲线参数
  memory_curve:
    stability: float             # 记忆稳定性
    last_strength: float         # 上次记忆强度
    next_review_date: date       # 下次建议复习日期
```

### 2.2 18种单词未掌握常见模式

#### 拼写类 (Spelling) - SP
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| SP_01 | 字母顺序颠倒 | beutiful → beautiful | 字母位置记错 |
| SP_02 | 漏写字母 | necesary → necessary | 遗漏某个字母 |
| SP_03 | 多写字母 | neccessary → necessary | 多余字母 |
| SP_04 | 错写字母 | recieve → receive | 字母写错 |
| SP_05 | 大小写错误 | china → China | 专有名词大小写 |

#### 形近词混淆类 (Similar) - SM
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| SM_01 | 完全形近词 | affect/effect | 整体相似的词 |
| SM_02 | 部分形近词 | through/though/thought | 部分相似 |
| SM_03 | 词根变形 | interested/interesting | 同根不同形 |

#### 词义类 (Meaning) - MN
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| MN_01 | 中文对应模糊 | 知道大概说不清 | 意思记忆不精确 |
| MN_02 | 多义词混淆 | 只记得一个意思 | 遗漏其他释义 |
| MN_03 | 近义词混淆 | big/large/great | 近义词区分不清 |

#### 用法类 (Usage) - US
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| US_01 | 词性混淆 | 不知道词性 | 名词动词分不清 |
| US_02 | 搭配错误 | make homework → do homework | 固定搭配错误 |
| US_03 | 时态变形 | goed → went | 不规则变形错误 |

#### 发音类 (Pronunciation) - PR
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| PR_01 | 重音位置错误 | 'record vs re'cord | 重音放错位置 |
| PR_02 | 音标对应错误 | 看到读不出 | 音标与发音联系弱 |

#### 记忆类 (Memory) - MM
| 代码 | 模式名称 | 示例 | 说明 |
|:---|:---|:---|:---|
| MM_01 | 完全没印象 | 像没见过 | 完全想不起来 |
| MM_02 | 联想错误 | 记成别的词意思 | 错误联想 |

### 2.3 北京市初一单词表结构

```yaml
BeijingGrade7Vocabulary:
  version: "2024"
  source: "北京市义务教育英语课程标准"
  
  categories:
    - name: "核心词汇"
      count: 约300词
      description: "教材高频出现，必须掌握"
      
    - name: "中考常考"
      count: 约200词
      description: "历年中考真题高频词"
      
    - name: "拓展词汇"
      count: 约100词
      description: "阅读理解常见词"
      
  word_entry:
    word: "necessary"
    meaning: "adj. 必要的，必需的"
    phonetic: "/'nesəsəri/"
    category: "核心词汇"
    unit: "Unit 5"              # 教材单元
    topic: ["日常生活", "学校"]
    similar_words: ["necessity", "necessarily"]  # 相关词
    common_confusion: ["nessesary"]              # 常见错误拼写
```

---

## 三、Skill 技能层

### 3.1 词汇选择算法 (VocabularySelector)

**功能**: 智能选择每周/每月需要学习的词汇

**输入**:
- 当前单词认知表
- 学习目标（每周新词数、复习词数）
- 当前日期

**输出**:
- 本周新学词汇列表
- 本周复习词汇列表

**算法逻辑**:

```python
class VocabularySelector:
    
    def select_weekly_vocabulary(self, student, week_plan):
        """
        选择本周学习词汇
        """
        # 1. 新词选择
        new_words = []
        candidates = self.get_grade_appropriate_words(student.grade)
        
        for word in candidates:
            if self.should_learn_new(student, word):
                new_words.append(word)
            if len(new_words) >= week_plan.new_words_count:
                break
        
        # 2. 复习词选择
        review_words = []
        for word_record in student.word_cognition_table.values():
            if self.needs_review(student, word_record):
                review_words.append(word_record)
        
        # 按优先级排序
        review_words.sort(key=lambda w: self.review_priority(w), reverse=True)
        review_words = review_words[:week_plan.review_words_count]
        
        return {
            "new_words": new_words,
            "review_words": review_words
        }
    
    def should_learn_new(self, student, word):
        """判断是否适合学习新词"""
        # 排除已掌握的
        if word in student.word_cognition_table:
            return False
        # 优先核心词汇
        if word.category == "核心词汇":
            return True
        # 按年级匹配
        return word.grade_level == student.grade
    
    def needs_review(self, student, word_record):
        """判断是否需要复习"""
        # 掌握度低于阈值
        if word_record.mastery_score < 80:
            return True
        # 超过复习间隔
        days_since_review = (today - word_record.last_review).days
        if days_since_review > 7:
            return True
        return False
    
    def review_priority(self, word_record):
        """计算复习优先级分数"""
        score = 0
        # 掌握度越低越优先
        score += (100 - word_record.mastery_score) * 0.4
        # 错误次数越多越优先
        score += word_record.wrong_count * 5
        # 长期未复习加分
        days_since = (today - word_record.last_review).days
        score += days_since * 0.5
        return score
```

### 3.2 词汇记忆曲线 (MemoryCurve)

**功能**: 计算每个单词的记忆衰减和最佳复习时间

**核心公式**:
```
记忆强度 = e^(-时间间隔/记忆稳定性) × 个人调整因子

其中:
- 时间间隔: 距离上次复习的天数
- 记忆稳定性: 基于历史表现动态调整
- 个人调整因子: 根据错误模式加权
```

**实现**:

```python
class MemoryCurve:
    
    # 艾宾浩斯遗忘曲线系数
    FORGETTING_COEFFICIENTS = {
        1: 0.58,   # 20分钟后
        2: 0.44,   # 1小时后
        3: 0.36,   # 9小时后
        4: 0.34,   # 1天后
        5: 0.28,   # 2天后
        6: 0.25,   # 6天后
        7: 0.21,   # 31天后
    }
    
    def calculate_memory_strength(self, word_record):
        """计算当前记忆强度"""
        days_since_review = self.days_since(word_record.last_review)
        
        # 基础遗忘曲线
        base_strength = math.exp(-days_since_review / word_record.stability)
        
        # 个人调整因子（根据错误模式）
        adjustment = self.calculate_adjustment(word_record)
        
        return base_strength * adjustment
    
    def calculate_adjustment(self, word_record):
        """根据个人错误模式计算调整因子"""
        adjustment = 1.0
        
        for pattern in word_record.error_patterns:
            # 不同错误模式影响不同
            if pattern.pattern_id.startswith("MM"):  # 记忆类
                adjustment *= 0.8  # 记忆问题严重
            elif pattern.pattern_id.startswith("SP"):  # 拼写类
                adjustment *= 0.9
            elif pattern.pattern_id.startswith("SM"):  # 形近词
                adjustment *= 0.85
                
        return adjustment
    
    def predict_optimal_review_date(self, word_record):
        """预测最佳复习日期"""
        # 当记忆强度降到30%时需要复习
        target_strength = 0.3
        
        # 反推需要的天数
        days_needed = -word_record.stability * math.log(target_strength)
        
        return word_record.last_review + timedelta(days=days_needed)
    
    def update_stability(self, word_record, result):
        """根据答题结果更新记忆稳定性"""
        if result.is_correct:
            # 答对了，稳定性增加
            word_record.stability *= 1.2
        else:
            # 答错了，稳定性降低
            word_record.stability *= 0.8
            
        # 限制范围
        word_record.stability = max(1.0, min(365, word_record.stability))
```

### 3.3 升级降级算法 (MasteryAlgorithm)

**功能**: 根据答题结果调整单词掌握分数

**评分规则**:

```python
class MasteryAlgorithm:
    
    # 等级划分
    LEVELS = {
        (0, 30): "陌生",      # Stranger
        (31, 50): "初识",     # Acquainted
        (51, 70): "熟悉",     # Familiar
        (71, 85): "掌握",     # Mastered
        (86, 100): "精通",    # Expert
    }
    
    def update_score(self, word_record, answer_result):
        """更新掌握分数"""
        old_score = word_record.mastery_score
        
        if answer_result.is_correct:
            new_score = self._calculate_correct_score(word_record, answer_result)
        else:
            new_score = self._calculate_wrong_score(word_record, answer_result)
        
        # 限制范围
        new_score = max(0, min(100, new_score))
        word_record.mastery_score = new_score
        
        # 更新等级
        word_record.mastery_level = self._get_level(new_score)
        
        return {
            "old_score": old_score,
            "new_score": new_score,
            "level_change": self._detect_level_change(old_score, new_score)
        }
    
    def _calculate_correct_score(self, word_record, result):
        """答对加分"""
        points = 5  # 基础分
        
        # 连续正确奖励
        streak = word_record.streak_correct
        points += streak * 2
        
        # 快速反应奖励（如果答题快）
        if result.response_time < 5:  # 5秒内
            points += 2
            
        # 高难度题目额外奖励
        if result.question_difficulty > 3:
            points += 3
            
        return word_record.mastery_score + points
    
    def _calculate_wrong_score(self, word_record, result):
        """答错扣分"""
        points = -10  # 基础扣分
        
        # 根据错误模式额外扣分
        if result.error_pattern:
            pattern = result.error_pattern
            if pattern.startswith("MM_01"):  # 完全没印象
                points -= 5
            elif pattern.startswith("SM_"):  # 形近词混淆
                points -= 3
            elif pattern.startswith("MN_"):  # 词义模糊
                points -= 2
        
        # 连续错误惩罚
        streak = word_record.streak_wrong
        points -= streak * 3
        
        return word_record.mastery_score + points
    
    def _get_level(self, score):
        """根据分数获取等级"""
        for (min_score, max_score), level in self.LEVELS.items():
            if min_score <= score <= max_score:
                return level
        return "陌生"
```

### 3.4 总体评估算法 (OverallAssessment)

**功能**: 评估当前整体词汇掌握情况

**输出指标**:

```python
class OverallAssessment:
    
    def generate_report(self, student):
        """生成总体评估报告"""
        
        # 基础统计
        total_words = len(student.word_cognition_table)
        
        # 等级分布
        level_distribution = self._calculate_level_distribution(student)
        
        # 错误模式统计
        error_pattern_stats = self._calculate_error_patterns(student)
        
        # 学习趋势
        learning_trend = self._calculate_trend(student)
        
        # 风险单词
        risk_words = self._identify_risk_words(student)
        
        return {
            "summary": {
                "total_words": total_words,
                "average_mastery": self._calculate_average_mastery(student),
                "weak_words_count": level_distribution.get("陌生", 0) + level_distribution.get("初识", 0),
                "mastered_words_count": level_distribution.get("掌握", 0) + level_distribution.get("精通", 0),
            },
            "level_distribution": level_distribution,
            "error_pattern_ranking": error_pattern_stats,
            "learning_trend": learning_trend,
            "risk_words": risk_words,
            "recommendations": self._generate_recommendations(student)
        }
    
    def _calculate_level_distribution(self, student):
        """计算等级分布"""
        distribution = {"陌生": 0, "初识": 0, "熟悉": 0, "掌握": 0, "精通": 0}
        for record in student.word_cognition_table.values():
            level = record.mastery_level
            distribution[level] = distribution.get(level, 0) + 1
        return distribution
    
    def _calculate_error_patterns(self, student):
        """统计错误模式频率"""
        pattern_counts = {}
        for record in student.word_cognition_table.values():
            for pattern in record.error_patterns:
                pid = pattern.pattern_id
                pattern_counts[pid] = pattern_counts.get(pid, 0) + pattern.count
        
        # 排序返回前10
        return sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    def _identify_risk_words(self, student):
        """识别高风险单词"""
        risk_words = []
        for word, record in student.word_cognition_table.items():
            risk_score = 0
            # 掌握度低
            if record.mastery_score < 30:
                risk_score += 3
            # 错误次数多
            if record.wrong_count > 5:
                risk_score += 2
            # 长期未复习
            if self.days_since(record.last_review) > 14:
                risk_score += 2
                
            if risk_score >= 5:
                risk_words.append({
                    "word": word,
                    "risk_score": risk_score,
                    "reason": self._get_risk_reason(record)
                })
        
        return sorted(risk_words, key=lambda x: x["risk_score"], reverse=True)[:10]
```

---

## 四、Experience 经验层

### 4.1 题库系统结构

```
experience/
├── question_bank/
│   ├── spelling/                    # 拼写类题目
│   │   ├── SP_01_letter_order.json  # 字母顺序颠倒
│   │   ├── SP_02_missing_letter.json
│   │   ├── SP_03_extra_letter.json
│   │   ├── SP_04_wrong_letter.json
│   │   └── SP_05_case_error.json
│   │
│   ├── similar_form/                # 形近词类
│   │   ├── SM_01_full_similar.json
│   │   ├── SM_02_partial_similar.json
│   │   └── SM_03_root_variant.json
│   │
│   ├── meaning/                     # 词义类
│   │   ├── MN_01_vague_meaning.json
│   │   ├── MN_02_multi_meaning.json
│   │   └── MN_03_synonym.json
│   │
│   ├── usage/                       # 用法类
│   │   ├── US_01_part_of_speech.json
│   │   ├── US_02_collocation.json
│   │   └── US_03_tense.json
│   │
│   ├── pronunciation/               # 发音类
│   │   ├── PR_01_stress.json
│   │   └── PR_02_phonetic.json
│   │
│   └── memory/                      # 记忆类
│       ├── MM_01_no_memory.json
│       └── MM_02_wrong_association.json
```

### 4.2 题目格式

```json
{
  "question_id": "SP_02_001",
  "pattern_id": "SP_02",
  "pattern_name": "漏写字母",
  
  "target_word": "necessary",
  "difficulty": 2,
  
  "question_type": "填空",
  "question_text": "补全单词：ne__ssa__y",
  "answer": "necessary",
  
  "hint": "注意：1个c，2个s",
  "explanation": "necessary的正确拼写是 n-e-c-e-s-s-a-r-y",
  
  "options": ["necesary", "neccessary", "necessary", "necassary"],
  
  "usage_stats": {
    "usage_count": 15,
    "correct_count": 9,
    "correct_rate": 0.6
  },
  
  "created_at": "2024-01-15",
  "source": "preset"
}
```

### 4.3 题目检索策略

```python
class QuestionBank:
    
    def search_questions(self, word, pattern_id, limit=3):
        """
        根据单词和错误模式检索题目
        """
        # 1. 查找该单词该模式的题目
        questions = self.query_by_word_and_pattern(word, pattern_id)
        
        # 2. 如果没有，查找同模式其他单词的题目
        if len(questions) < limit:
            similar = self.query_by_pattern(pattern_id, exclude_word=word)
            questions.extend(similar)
        
        # 3. 按优先级排序
        questions.sort(key=lambda q: self._question_priority(q), reverse=True)
        
        return questions[:limit]
    
    def _question_priority(self, question):
        """计算题目优先级"""
        score = 0
        
        # 正确率接近50%的题目最好（区分度高）
        accuracy = question.usage_stats.correct_rate
        score += 1 - abs(accuracy - 0.5) * 2
        
        # 使用次数少的优先
        usage = question.usage_stats.usage_count
        score += 1 / (1 + usage * 0.1)
        
        # 难度适中
        if 2 <= question.difficulty <= 3:
            score += 0.5
            
        return score
```

### 4.4 LLM 动态生成策略

```python
class LLMQuestionGenerator:
    
    def should_generate(self, word_record, pattern_id):
        """判断是否需要生成新题目"""
        # 该错误模式出现3次以上
        pattern_count = sum(
            1 for p in word_record.error_patterns 
            if p.pattern_id == pattern_id
        )
        
        # 该单词该模式的题目少于3道
        existing_count = self.count_existing_questions(word_record.word, pattern_id)
        
        return pattern_count >= 3 and existing_count < 3
    
    def generate_question(self, word, pattern_id):
        """调用LLM生成针对性题目"""
        
        prompt = f"""
        请为单词 "{word}" 生成一道针对错误模式 "{pattern_id}" 的练习题。
        
        错误模式说明：{self.get_pattern_description(pattern_id)}
        
        要求：
        1. 题目要针对该错误模式设计
        2. 难度适中（初一水平）
        3. 包含提示和解析
        4. 如果是选择题，提供4个选项
        
        输出格式：
        {{
          "question_type": "题目类型",
          "question_text": "题目内容",
          "answer": "正确答案",
          "hint": "提示",
          "explanation": "解析"
        }}
        """
        
        # 调用LLM生成
        response = llm.generate(prompt)
        question = json.loads(response)
        
        # 保存到题库
        self.save_question(question, word, pattern_id)
        
        return question
```

---

## 五、Judgement 判断层

### 5.1 复习习题集 (ReviewExerciseSet)

```python
class ReviewExerciseSet:
    """
    Judgement层: 复习习题集生成
    
    位置：S2分析之后，接收S2的推荐题目，组织成测试
    """
    
    def generate_exercises(self, review_words, max_questions=15):
        """
        生成今日复习习题集
        
        输入：
            - review_words: MC1决策的复习单词列表
              每个元素包含: word, s1_result, decision, s2_result
        
        输出：
            - 组织好的习题集
        """
        
        exercises = []
        
        # 为每个复习单词生成题目
        for item in review_words:
            word = item["word"]
            s2_result = item["s2_result"]
            
            # 从S2推荐的题目中选择
            recommended_questions = s2_result["recommended_questions"]
            
            # 根据掌握度决定题目数量
            mastery_score = item["s1_result"]["mastery_score"]
            question_count = self._determine_question_count(mastery_score)
            
            # 选择题目
            selected = recommended_questions[:question_count]
            
            # 添加到习题集
            for question in selected:
                exercises.append({
                    "word": word,
                    "question": question,
                    "pattern_id": s2_result["primary_error"],
                    "focus_hint": s2_result["focus_hint"],
                    "mastery_score": mastery_score
                })
            
            if len(exercises) >= max_questions:
                break
        
        # 按难度递进排序
        exercises.sort(key=lambda e: e["question"].difficulty)
        
        return {
            "exercises": exercises,
            "estimated_time": len(exercises) * 1.5,
            "word_count": len(set(e["word"] for e in exercises))
        }
    
    def _determine_question_count(self, mastery_score):
        """根据掌握度决定题目数量"""
        if mastery_score < 30:
            return 3  # 陌生词多练习
        elif mastery_score < 60:
            return 2  # 熟悉词适量练习
        else:
            return 1  # 掌握词巩固即可
```

### 5.2 自适应出题策略

```python
class AdaptiveStrategy:
    
    STRATEGIES = {
        "陌生": {
            "question_types": ["看词选义", "看义选词", "拼写填空"],
            "question_count": (5, 8),
            "focus": "建立初步记忆"
        },
        "初识": {
            "question_types": ["拼写", "选择", "连线"],
            "question_count": (4, 6),
            "focus": "强化记忆"
        },
        "熟悉": {
            "question_types": ["填空", "搭配", "语境选择"],
            "question_count": (3, 5),
            "focus": "用法掌握"
        },
        "掌握": {
            "question_types": ["造句", "综合应用", "快速反应"],
            "question_count": (2, 3),
            "focus": "防止遗忘"
        },
        "精通": {
            "question_types": ["快速拼写", "一词多义"],
            "question_count": (1, 2),
            "focus": "保持熟练"
        }
    }
    
    def get_strategy(self, word_record):
        """根据单词掌握度获取出题策略"""
        level = word_record.mastery_level
        strategy = self.STRATEGIES.get(level, self.STRATEGIES["陌生"])
        
        # 如果有特定错误模式，调整策略
        if word_record.error_patterns:
            primary_pattern = word_record.error_patterns[0]
            strategy = self._adjust_for_error_pattern(strategy, primary_pattern)
        
        return strategy
    
    def _adjust_for_error_pattern(self, strategy, pattern):
        """根据错误模式调整策略"""
        adjusted = strategy.copy()
        
        if pattern.pattern_id.startswith("SP"):  # 拼写问题
            adjusted["question_types"].insert(0, "拼写纠正")
            
        elif pattern.pattern_id.startswith("SM"):  # 形近词混淆
            adjusted["question_types"].insert(0, "形近词对比")
            
        elif pattern.pattern_id.startswith("MN"):  # 词义问题
            adjusted["question_types"].insert(0, "词义辨析")
            
        return adjusted
```

---

## 六、S1/S2/MC 认知架构层

### 6.1 S1 - 记忆提取层

```python
class S1MemoryRetrieval:
    """
    S1: 记忆提取层
    
    功能：从单词认知表中提取掌握程度信息
    模拟用户看到单词时的直觉反应
    """
    
    def retrieve(self, student, word):
        """
        提取单词的记忆状态
        
        返回：
        {
            "word": "necessary",
            "mastery_score": 45,
            "memory_status": "hesitant",  # confident/hesitant/blank
            "memory_strength": 0.4,
            "last_error_pattern": "SP_02",
            "intuition": "好像记得，但不确定怎么拼"
        }
        """
        record = student.word_cognition_table.get(word)
        
        if not record:
            return {
                "word": word,
                "memory_status": "blank",
                "memory_strength": 0,
                "intuition": "完全没印象"
            }
        
        # 计算记忆强度
        strength = self.memory_curve.calculate_memory_strength(record)
        
        # 判断记忆状态
        if strength > 0.7:
            status = "confident"
            intuition = "记得很清楚"
        elif strength > 0.3:
            status = "hesitant"
            intuition = "有点印象但不确定"
        else:
            status = "blank"
            intuition = "想不起来了"
        
        return {
            "word": word,
            "mastery_score": record.mastery_score,
            "memory_status": status,
            "memory_strength": strength,
            "last_error_pattern": record.error_patterns[0].pattern_id if record.error_patterns else None,
            "intuition": intuition
        }
```

### 6.2 S2 - 错误模式分析层

```python
class S2ErrorPatternAnalysis:
    """
    S2: 错误模式分析层
    
    功能：分析用户的错误模式，从题库搜索对应题目
    """
    
    def analyze(self, student, word, s1_result):
        """
        分析错误模式并检索题目
        
        返回：
        {
            "word": "necessary",
            "primary_error": "SP_02",
            "error_likelihood": {
                "SP_02": 0.6,
                "SP_04": 0.3,
                "MM_01": 0.1
            },
            "recommended_questions": [...],
            "focus_hint": "注意：1个c，2个s"
        }
        """
        record = student.word_cognition_table.get(word)
        
        # 分析错误模式概率
        error_likelihood = self._calculate_error_likelihood(record)
        
        # 获取主要错误模式
        primary_error = max(error_likelihood, key=error_likelihood.get)
        
        # 从题库搜索题目
        questions = self.question_bank.search_questions(
            word=word,
            pattern_id=primary_error,
            limit=3
        )
        
        # 生成针对性提示
        hint = self._generate_hint(primary_error, word)
        
        return {
            "word": word,
            "primary_error": primary_error,
            "error_likelihood": error_likelihood,
            "recommended_questions": questions,
            "focus_hint": hint
        }
    
    def _calculate_error_likelihood(self, record):
        """计算各种错误模式的可能性"""
        likelihood = {}
        
        if not record or not record.error_patterns:
            # 没有历史，默认均匀分布
            return {f"SP_{i:02d}": 0.1 for i in range(1, 6)}
        
        # 基于历史错误统计
        total_errors = sum(p.count for p in record.error_patterns)
        for pattern in record.error_patterns:
            likelihood[pattern.pattern_id] = pattern.count / total_errors
        
        return likelihood
```

### 6.3 MC1 - 复习决策层

```python
class MC1ReviewDecision:
    """
    MC1: 复习决策层
    
    功能：根据S1返回的记忆状态，判断是否需要复习
    
    位置：MC2调度 → S1提取 → MC1决策 → S2分析 → Judgement生成
    """
    
    THRESHOLDS = {
        "mastery_low": 50,      # 掌握度低于此值必须复习
        "memory_weak": 0.3,     # 记忆强度低于此值需要复习
        "max_interval": 7,      # 超过7天必须复习
    }
    
    def decide(self, student, word, s1_result):
        """
        判断是否需要复习
        
        输入：
            - s1_result: S1返回的记忆状态
            
        返回：
        {
            "needs_review": True,
            "reason": "掌握度低于50",
            "s1_result": {...}  # 原样返回S1结果
        }
        """
        # 基于S1结果进行决策
        needs_review, reason = self._evaluate(s1_result, student, word)
        
        return {
            "needs_review": needs_review,
            "reason": reason,
            "s1_result": s1_result
        }
    
    def batch_decide(self, student, candidate_words):
        """
        批量决策，返回需要复习的单词列表
        
        流程：
        1. MC2提供候选单词
        2. S1批量提取记忆状态
        3. MC1批量决策
        """
        review_list = []
        
        for word in candidate_words:
            # S1提取（实际调用在控制器中）
            s1_result = self.s1.retrieve(student, word)
            
            # MC1决策
            decision = self.decide(student, word, s1_result)
            
            if decision["needs_review"]:
                review_list.append({
                    "word": word,
                    "priority": self._calculate_priority(decision),
                    "decision": decision
                })
        
        # 按优先级排序
        review_list.sort(key=lambda x: x["priority"], reverse=True)
        
        return review_list
    
    def _evaluate(self, s1_result, student, word):
        """评估是否需要复习"""
        record = student.word_cognition_table.get(word)
        
        # 规则1：掌握度低
        if s1_result["mastery_score"] < self.THRESHOLDS["mastery_low"]:
            return True, f"掌握度{s1_result['mastery_score']}低于阈值"
        
        # 规则2：记忆强度弱
        if s1_result["memory_strength"] < self.THRESHOLDS["memory_weak"]:
            return True, "记忆强度不足"
        
        # 规则3：长期未复习
        if record:
            days_since = (datetime.now() - record.last_review).days
            if days_since > self.THRESHOLDS["max_interval"]:
                return True, f"已{days_since}天未复习"
        
        # 规则4：有未解决的错误模式
        if record and record.error_patterns:
            recent_errors = [p for p in record.error_patterns 
                           if (datetime.now() - p.last_occurred).days < 7]
            if recent_errors:
                return True, "近期有错误记录"
        
        return False, "状态良好"
    
    def get_review_words(self, student, max_words=10):
        """获取需要复习的单词列表"""
        review_list = []
        
        for word in student.word_cognition_table.keys():
            decision = self.decide(student, word)
            if decision["needs_review"]:
                review_list.append({
                    "word": word,
                    "priority": self._calculate_priority(decision),
                    "decision": decision
                })
        
        # 按优先级排序
        review_list.sort(key=lambda x: x["priority"], reverse=True)
        
        return review_list[:max_words]
```

### 6.4 MC2 - 启动决策层（简化版）

```python
class MC2StartupDecision:
    """
    MC2: 启动决策层
    
    功能：判断学习流程的入口点
    
    简化设计：
    - 系统初始化/新单词 → 直接从 S2 开始（生成初始测试）
    - 已有学习记录 → 从 S1 开始（基于记忆状态决策）
    
    实际流程由控制器根据 MC2 决策执行
    """
    
    def decide_entry_point(self, student, word):
        """
        决定该单词的学习入口
        
        返回：
        {
            "entry_point": "s1" | "s2",
            "reason": "..."
        }
        """
        record = student.word_cognition_table.get(word)
        
        # 情况1：完全新词（从未学过）
        if not record:
            return {
                "entry_point": "s2",
                "reason": "新词，直接生成初始测试"
            }
        
        # 情况2：有记录但学习次数很少（< 3次）
        if record.review_count < 3:
            return {
                "entry_point": "s2", 
                "reason": "学习次数少，需要更多测试建立认知"
            }
        
        # 情况3：有完整学习记录
        return {
            "entry_point": "s1",
            "reason": "有学习记录，基于记忆状态决策"
        }
    
    def decide_batch_entry(self, student, candidate_words):
        """
        批量决定入口点，分组处理
        
        返回：
        {
            "s1_words": [word1, word2, ...],  # 走 S1 → MC1 → S2 流程
            "s2_words": [word3, word4, ...]   # 直接走 S2 流程
        }
        """
        s1_words = []
        s2_words = []
        
        for word in candidate_words:
            decision = self.decide_entry_point(student, word)
            if decision["entry_point"] == "s1":
                s1_words.append(word)
            else:
                s2_words.append(word)
        
        return {
            "s1_words": s1_words,
            "s2_words": s2_words
        }
```

### 6.5 主控制器流程

```python
class LearningController:
    """
    主控制器：协调各层执行
    """
    
    def generate_daily_exercises(self, student):
        """生成今日习题"""
        
        # 1. 选择候选单词
        candidate_words = self.vocab_selector.select_candidates(student)
        
        # 2. MC2: 决定入口点
        entry_decision = self.mc2.decide_batch_entry(student, candidate_words)
        
        review_items = []
        
        # 3. 处理 S1 路径的单词
        for word in entry_decision["s1_words"]:
            # S1 → MC1 → S2
            s1_result = self.s1.retrieve(student, word)
            mc1_decision = self.mc1.decide(student, word, s1_result)
            
            if mc1_decision["needs_review"]:
                s2_result = self.s2.analyze(student, word, s1_result)
                review_items.append({
                    "word": word,
                    "s1_result": s1_result,
                    "s2_result": s2_result
                })
        
        # 4. 处理 S2 路径的单词（新词/少练习词）
        for word in entry_decision["s2_words"]:
            # 直接 S2（使用默认/通用分析）
            s2_result = self.s2.analyze_new_word(student, word)
            review_items.append({
                "word": word,
                "s1_result": None,  # 无S1结果
                "s2_result": s2_result
            })
        
        # 5. Judgement: 生成习题集
        exercises = self.judgement.generate_exercises(review_items)
        
        return exercises
```

### 6.5 MC3 - 预警监控层

```python
class MC3AlertMonitor:
    """
    MC3: 预警监控层
    
    功能：监控学习状态，发出预警
    """
    
    ALERT_RULES = {
        "no_study_3_days": {
            "condition": "连续3天未学习",
            "level": "warning"
        },
        "word_wrong_5_times": {
            "condition": "某单词错误超过5次",
            "level": "critical"
        },
        "mastery_dropping": {
            "condition": "整体掌握度下降",
            "level": "warning"
        },
        "pattern_recurring": {
            "condition": "某错误模式频繁出现",
            "level": "info"
        }
    }
    
    def check_alerts(self, student):
        """检查预警"""
        alerts = []
        
        # 检查1：连续未学习
        if self._days_since_last_study(student) >= 3:
            alerts.append({
                "type": "no_study",
                "level": "warning",
                "message": f"已连续{self._days_since_last_study(student)}天未学习",
                "action": "建议今日至少完成5道题目"
            })
        
        # 检查2：问题单词
        problem_words = self._find_problem_words(student)
        for word in problem_words:
            alerts.append({
                "type": "problem_word",
                "level": "critical",
                "message": f"单词 '{word}' 错误次数过多",
                "action": "建议重点复习，增加练习量"
            })
        
        # 检查3：错误模式趋势
        pattern_trend = self._analyze_pattern_trend(student)
        if pattern_trend["is_increasing"]:
            alerts.append({
                "type": "pattern_trend",
                "level": "info",
                "message": f"'{pattern_trend['pattern_id']}' 错误增加",
                "action": "建议针对性练习"
            })
        
        return alerts
```

---

## 七、完整数据流

```
┌─────────────────────────────────────────────────────────────────────────┐
│                            每日学习流程                                  │
└─────────────────────────────────────────────────────────────────────────┘

1. 启动学习
   │
   ▼
┌─────────────────┐
│   MC2 启动决策   │  判断入口点：S1 还是 S2？
│                 │  - 新词/少练习 → 走 S2 路径
│                 │  - 有记录 → 走 S1 路径
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐  ┌────────┐
│ S1路径  │  │ S2路径  │
│        │  │        │
│ S1提取  │  │ 直接S2  │
│  ↓     │  │ 新词分析 │
│ MC1决策 │  │        │
│  ↓     │  │        │
│ S2分析  │  │        │
└───┬────┘  └────┬───┘
    │            │
    └─────┬──────┘
          │
          ▼
┌─────────────────┐
│  Judgement 层    │  生成习题集
│                 │  （接收S2推荐的题目）
└────────┬────────┘
          │
          ▼
┌─────────────────┐
│   Test 测试      │  闺女答题
│                 │  - 展示题目
│                 │  - 收集答案
│                 │  - 判断对错
└────────┬────────┘
          │
          ▼
┌─────────────────┐
│   更新各库       │
│                 │
│  ┌───────────┐  │  1. 更新单词认知表(Knowledge)
│  │ Knowledge │  │     - Skill升级降级算法调整mastery_score
│  │  单词认知表 │  │     - 记录错误模式
│  └───────────┘  │     - 更新学习历史
│                 │
│  ┌───────────┐  │  2. 更新错题库(Experience)
│  │ Experience│  │     - 记录错题详情
│  │  错题库    │  │     - 更新题目使用统计
│  └───────────┘  │
│                 │
│  ┌───────────┐  │  3. 更新题库(Experience)
│  │ Experience│  │     - 如需要，LLM生成新题
│  │  题库      │  │     - 保存到对应错误模式分类
│  └───────────┘  │
└─────────────────┘
```

### 流程分支说明

| 场景 | 入口 | 流程 | 说明 |
|:---|:---|:---|:---|
| **新词首次** | MC2 → S2 | S2 → Judgement → Test → 更新 | 无历史，直接生成初始测试 |
| **学习<3次** | MC2 → S2 | S2 → Judgement → Test → 更新 | 练习不足，继续测试 |
| **正常复习** | MC2 → S1 | S1 → MC1 → S2 → Judgement → Test → 更新 | 基于记忆状态决策 |
| **MC1跳过** | MC2 → S1 | S1 → MC1(无需复习) | 记忆良好，暂不复习 |
│                 │  - 升级降级算法执行
│                 │  - 总体评估统计
└─────────────────┘
```

### 流程说明

| 步骤 | 层级 | 功能 | 输入 | 输出 |
|:---|:---|:---|:---|:---|
| 1 | MC2 | 调度 | 学习目标 | 候选单词列表 |
| 2 | S1 | 记忆提取 | 候选单词 | 各单词记忆状态 |
| 3 | MC1 | 决策 | S1结果 | 需复习单词列表 |
| 4 | S2 | 错误分析 | 需复习单词 | 推荐题目+提示 |
| 5 | Judgement | 生成习题 | S2结果 | 今日习题集 |
| 6 | Test | 测试 | 习题集 | 答题结果 |
| 7 | 更新 | 持久化 | 答题结果 | 更新各库数据 |

---

## 八、元认知层 (Meta-Cognition Layer)

### 8.1 设计哲学

> 元认知层的核心任务：**让系统意识到自己的预测能力，并在预测偏差处学习。**

这不是一个独立的"层"，而是贯穿整个系统的**观察-反思-修正**机制。

### 8.2 预测准确度追踪

```python
class MetaCognitiveMonitor:
    """
    元认知监控器
    
    追踪各层的预测准确度，发现系统性偏差
    """
    
    def __init__(self):
        self.prediction_history = []
        self.accuracy_stats = {
            "s1_memory_prediction": [],      # S1记忆状态预测准确度
            "s2_error_prediction": [],       # S2错误模式预测准确度
            "mc1_review_decision": [],       # MC1复习决策正确率
            "hint_effectiveness": []         # 提示有效性
        }
    
    def record_prediction(self, layer, prediction, actual_result):
        """
        记录预测与实际结果
        
        Args:
            layer: 哪个层做的预测 ("s1"/"s2"/"mc1")
            prediction: 预测内容
            actual_result: 实际结果
        """
        record = {
            "timestamp": datetime.now(),
            "layer": layer,
            "prediction": prediction,
            "actual": actual_result,
            "accuracy": self._calculate_accuracy(prediction, actual_result)
        }
        self.prediction_history.append(record)
        self.accuracy_stats[f"{layer}_prediction"].append(record["accuracy"])
    
    def analyze_bias(self, layer, window_size=50):
        """
        分析某层的系统性偏差
        
        返回：
        {
            "mean_accuracy": 0.65,           # 平均准确度
            "trend": "declining",            # 趋势：improving/stable/declining
            "systematic_bias": "overconfident",  # 系统性偏差类型
            "recommendation": "调整S1的记忆强度阈值"
        }
        """
        recent = self.accuracy_stats[f"{layer}_prediction"][-window_size:]
        
        mean_acc = sum(recent) / len(recent)
        
        # 检测趋势
        first_half = sum(recent[:len(recent)//2]) / (len(recent)//2)
        second_half = sum(recent[len(recent)//2:]) / (len(recent)//2)
        
        if second_half > first_half + 0.1:
            trend = "improving"
        elif second_half < first_half - 0.1:
            trend = "declining"
        else:
            trend = "stable"
        
        # 检测系统性偏差
        if mean_acc < 0.5:
            bias = "严重欠拟合"
        elif mean_acc > 0.9:
            bias = "可能过拟合"
        else:
            bias = "正常范围"
        
        return {
            "mean_accuracy": mean_acc,
            "trend": trend,
            "systematic_bias": bias,
            "recommendation": self._generate_recommendation(layer, mean_acc, trend)
        }
```

### 8.3 模型自校正机制

```python
class ModelSelfCorrection:
    """
    模型自校正器
    
    当检测到系统性偏差时，自动调整参数
    """
    
    def __init__(self, meta_monitor):
        self.monitor = meta_monitor
        self.correction_rules = {
            "s1": {
                "low_accuracy": self._adjust_s1_thresholds,
                "overconfident": self._increase_s1_conservatism
            },
            "s2": {
                "pattern_mismatch": self._retrain_error_patterns,
                "hint_ineffective": self._adjust_hint_strategy
            },
            "mc1": {
                "false_positive": self._adjust_review_threshold,
                "false_negative": self._lower_review_threshold
            }
        }
    
    def check_and_correct(self, layer):
        """
        检查某层是否需要校正，如需则执行
        """
        bias_analysis = self.monitor.analyze_bias(layer)
        
        if bias_analysis["mean_accuracy"] < 0.6:
            # 准确度太低，需要校正
            correction_func = self.correction_rules[layer]["low_accuracy"]
            correction_func()
            
            return {
                "corrected": True,
                "reason": f"{layer}准确度低于60%",
                "action": correction_func.__name__
            }
        
        return {"corrected": False}
    
    def _adjust_s1_thresholds(self):
        """调整S1的记忆强度阈值"""
        # 如果S1经常高估记忆（预测confident实际blank）
        # 则提高confident的阈值，让S1更"保守"
        pass
    
    def _retrain_error_patterns(self):
        """重新分析错误模式分布"""
        # 如果S2预测的错误模式与实际不符
        # 则基于最近的数据重新计算错误模式概率
        pass
```

### 8.4 元认知报告

```python
def generate_metacognitive_report(student, days=7):
    """
    生成元认知报告——系统的"自我反思"
    
    这不是给闺女看的，是给家长/设计者看的
    展示系统如何"理解"闺女的学习模式
    """
    
    monitor = MetaCognitiveMonitor()
    
    report = {
        "system_self_awareness": {
            "s1_knows": "我能预测闺女对单词的直觉反应",
            "s1_boundary": "但我不知道她为什么会这样反应",
            "s2_knows": "我能分析她的错误模式",
            "s2_boundary": "但我不知道这次会不会错",
            "mc1_knows": "我能判断她是否需要复习",
            "mc1_boundary": "但我不知道复习有没有用"
        },
        
        "prediction_accuracy": {
            "s1_memory_status": monitor.get_accuracy("s1", days),
            "s2_error_pattern": monitor.get_accuracy("s2", days),
            "mc1_review_need": monitor.get_accuracy("mc1", days)
        },
        
        "learning_insights": {
            "what_we_learned": [
                "闺女对形近词的混淆率比预期高20%",
                "S1在判断'hesitant'状态时准确率较低",
                "给提示后正确率提升35%"
            ],
            "what_we_dont_know": [
                "为什么有些词她明明记得却拼错",
                "今天的状态是否影响她的表现",
                "长期记忆是否真的形成了"
            ]
        },
        
        "model_adjustments": [
            {
                "date": "2024-01-15",
                "reason": "S1高估记忆强度",
                "action": "将confident阈值从0.7提高到0.75",
                "result": "准确度从58%提升到67%"
            }
        ]
    }
    
    return report
```

### 8.5 元认知层的价值

| 传统系统 | Symbiont + 元认知 |
|:---|:---|
| 静态规则 | 动态自适应 |
| 一次配置 | 持续进化 |
| 黑盒预测 | 可解释的预测+偏差分析 |
| 只关注学生 | 同时关注"系统对学生的理解" |
| 无法改进 | 通过预测-验证循环自我改进 |

---

## 九、文件结构

```
english_trainer_v3/
├── README.md
├── config/
│   └── settings.yaml              # 系统配置
│
├── knowledge/                     # Knowledge 层
│   ├── __init__.py
│   ├── word_cognition_table.py    # 单词认知表模型
│   ├── error_patterns.py          # 18种错误模式定义
│   ├── beijing_grade7_vocab.py    # 北京初一单词表
│   └── data/
│       ├── word_cognition/        # 学生认知表存储
│       │   └── {student_id}.json
│       └── vocabularies/
│           └── beijing_grade7.json
│
├── skills/                        # Skill 层
│   ├── __init__.py
│   ├── vocab_selector.py          # 词汇选择算法
│   ├── memory_curve.py            # 记忆曲线计算
│   ├── mastery_algorithm.py       # 升级降级算法
│   └── assessment.py              # 总体评估算法
│
├── experience/                    # Experience 层
│   ├── __init__.py
│   ├── question_bank.py           # 题库管理
│   ├── question_generator.py      # LLM题目生成
│   └── bank/                      # 题库文件
│       ├── spelling/
│       ├── similar_form/
│       ├── meaning/
│       ├── usage/
│       ├── pronunciation/
│       └── memory/
│
├── judgement/                     # Judgement 层
│   ├── __init__.py
│   ├── exercise_set.py            # 复习习题集
│   └── adaptive_strategy.py       # 自适应策略
│
├── cognition/                     # S1/S2/MC 层
│   ├── __init__.py
│   ├── s1_memory.py               # S1 记忆提取
│   ├── s2_error_analysis.py       # S2 错误分析
│   └── mc_controller.py           # MC 控制器
│
├── ui/                            # 用户界面
│   ├── __init__.py
│   ├── cli.py                     # 命令行界面
│   └── reports.py                 # 报告生成
│
└── main.py                        # 程序入口
```

---

## 十、对话记录与思考过程

### 10.1 设计演进

**初始需求**：闺女英语单词记忆工具

**关键洞察**（来自对话）：
> "认知不是你知道的事情，而是你知道的边界。"

这一洞察彻底改变了设计方向：
- 从"记录对错" → "预测-验证-修正"
- 从"静态题库" → "动态演化系统"
- 从"辅助工具" → "共生学习伙伴"

**架构演进**：
```
v1.0: S1/S2/MC 基础架构
    ↓
v2.0: 增加多样化题型
    ↓
v2.1: 增加LLM智能题库
    ↓
v3.0: 七层认知架构 + 元认知层
    - Knowledge: 单词认知表 + 18种错误模式
    - Skill: 词汇选择/记忆曲线/升级降级/总体评估
    - Experience: 按错误模式组织的题库
    - Judgement: 自适应习题集
    - S1/S2/MC: 记忆提取/错误分析/复习决策
    - 元认知层: 预测准确度追踪与模型自校正
```

**流程修正**：
```
最初: MC2 → S1 → MC1 → S2 → Judgement
修正: MC2作为入口判断 → S1路径 或 S2路径
     （新词走S2，复习词走S1→MC1→S2）
```

### 10.2 核心设计决策

| 决策 | 理由 |
|:---|:---|
| 18种错误模式 | 覆盖拼写/形近词/词义/用法/发音/记忆六大类 |
| S1预测记忆状态 | 模拟用户直觉，快速判断 |
| S2分析错误模式 | 深度分析，为出题提供依据 |
| MC1决策是否复习 | 基于S1结果，避免无效复习 |
| 元认知层 | 追踪预测准确度，实现系统自进化 |
| 双循环学习 | 内循环（学生学）+ 外循环（系统学） |

### 10.3 理论支撑

- **Flavell 元认知理论**: 对认知的认知
- **Kahneman 双过程理论**: 系统1/系统2
- **Ericsson 刻意练习**: 在学习区练习
- **von Foerster 二阶控制论**: 系统观察自身
- **Varela 生成论**: 认知是共同生成

---

## 十一、待办事项

- [ ] 创建 Knowledge 层数据模型
- [ ] 定义 18 种错误模式详细规范
- [ ] 收集/生成北京市初一单词表
- [ ] 实现 Skill 层核心算法
- [ ] 设计 Experience 层题库结构
- [ ] 实现 S1/S2/MC 认知架构
- [ ] 开发 Judgement 层习题集生成
- [ ] 构建用户交互界面
- [ ] 集成测试与优化

---

*文档版本: v3.0*  
*最后更新: 2026-04-16*  
*架构设计: Symbiont 七层认知架构*
