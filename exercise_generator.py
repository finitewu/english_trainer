"""
题型生成器 - 根据遗忘模式自动生成练习题
"""
import json
import random
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Exercise:
    """练习题"""
    type: str
    question: str
    options: List[str]
    answer: str
    word: str
    explanation: str


class ExerciseGenerator:
    """题型生成器"""
    
    # 题型模板
    TEMPLATES = {
        "形近词辨析": {
            "name": "形近词辨析：选择正确拼写",
            "description": "给出形近词，选择正确拼写",
            "difficulty": "medium"
        },
        "同音词选择": {
            "name": "同音词选择：根据句子意思选词",
            "description": "根据句子意思，选择正确单词",
            "difficulty": "medium"
        },
        "单词拼写": {
            "name": "单词拼写：补全单词",
            "description": "根据提示补全单词",
            "difficulty": "easy"
        },
        "词缀派生": {
            "name": "词缀派生：添加前缀/后缀",
            "description": "根据提示添加词缀",
            "difficulty": "medium"
        },
        "一词多义": {
            "name": "一词多义：选择正确意思",
            "description": "根据语境选择正确含义",
            "difficulty": "medium"
        },
        "短语搭配": {
            "name": "短语搭配：选择正确介词/短语",
            "description": "选择正确的固定搭配",
            "difficulty": "hard"
        },
        "中文释义": {
            "name": "中文释义：写出英文单词",
            "description": "根据中文写出英文",
            "difficulty": "easy"
        },
        "英英释义": {
            "name": "英英释义：配对单词和解释",
            "description": "匹配单词和英文解释",
            "difficulty": "medium"
        }
    }
    
    def __init__(self, vocab_file: str = None):
        """初始化"""
        self.vocab_data = []
        if vocab_file:
            self.load_vocab(vocab_file)
    
    def load_vocab(self, file_path: str):
        """加载词汇库"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.vocab_data = data.get('words', [])
    
    def get_words_by_category(self, category: str) -> List[Dict]:
        """按分类获取词汇"""
        return [w for w in self.vocab_data if w.get('category') == category]
    
    def get_words_with_similar(self) -> List[Dict]:
        """获取有形近词的词汇"""
        return [w for w in self.vocab_data if w.get('similar')]
    
    def generate_exercises(self, 
                          count: int = 10, 
                          types: List[str] = None,
                          category: str = None) -> List[Exercise]:
        """生成练习题"""
        if types is None:
            types = list(self.TEMPLATES.keys())
        
        exercises = []
        
        # 根据类型选择生成策略
        for qtype in types:
            if qtype == "形近词辨析":
                exercises.extend(self._generate_similar_form(count // len(types)))
            elif qtype == "同音词选择":
                exercises.extend(self._generate_homophone(count // len(types)))
            elif qtype == "单词拼写":
                exercises.extend(self._generate_spelling(count // len(types)))
            elif qtype == "词缀派生":
                exercises.extend(self._generate_affix(count // len(types)))
            elif qtype == "一词多义":
                exercises.extend(self._generate_multi_meaning(count // len(types)))
            elif qtype == "短语搭配":
                exercises.extend(self._generate_phrase(count // len(types)))
            elif qtype == "中文释义":
                exercises.extend(self._generate_chinese_meaning(count // len(types)))
        
        random.shuffle(exercises)
        return exercises[:count]
    
    def _generate_similar_form(self, count: int) -> List[Exercise]:
        """生成形近词辨析题"""
        exercises = []
        words = self.get_words_with_similar()
        
        for word in words[:count]:
            if not word.get('similar'):
                continue
            
            similar = word['similar']
            meaning = word.get('meaning', '')
            
            # 生成干扰选项
            options = self._generate_distractors(word['word'], similar, 'similar')
            
            exercises.append(Exercise(
                type="形近词辨析",
                question=f"哪个单词表示「{meaning.split('。')[0]}」？",
                options=options,
                answer=word['word'],
                word=word['word'],
                explanation=f"注意区分 {word['word']} 和 {similar}"
            ))
        
        return exercises
    
    def _generate_homophone(self, count: int) -> List[Exercise]:
        """生成同音词选择题"""
        # 常见同音词组
        homophone_groups = [
            ("their", "there", "they're"),
            ("to", "too", "two"),
            ("write", "right"),
            ("sun", "son"),
            ("see", "sea"),
            ("for", "four"),
            ("no", "know"),
            ("by", "buy"),
            ("hear", "here"),
            ("where", "wear"),
        ]
        
        exercises = []
        for group in homophone_groups[:count]:
            correct = random.choice(group)
            sentence_stubs = [
                f"I need ___ time to finish.",
                f"___ is my book.",
                f"I ___ it very much.",
            ]
            
            exercises.append(Exercise(
                type="同音词选择",
                question=random.choice(sentence_stubs),
                options=list(group),
                answer=correct,
                word="/".join(group),
                explanation=f"这些单词发音相同，但意思不同"
            ))
        
        return exercises
    
    def _generate_spelling(self, count: int) -> List[Exercise]:
        """生成单词拼写题"""
        exercises = []
        
        for word in self.vocab_data[:count]:
            word_str = word['word']
            if len(word_str) < 4:
                continue
            
            # 隐藏中间部分
            visible = word_str[0] + "_" * (len(word_str) - 2) + word_str[-1]
            
            exercises.append(Exercise(
                type="单词拼写",
                question=f"补全单词: {visible}",
                options=[],
                answer=word_str,
                word=word_str,
                explanation=word.get('hint', f"首字母是 {word_str[0]}")
            ))
        
        return exercises
    
    def _generate_affix(self, count: int) -> List[Exercise]:
        """生成词缀派生题"""
        exercises = []
        
        # 常见词缀规则
        affix_rules = [
            ("happy", "unhappy", "un-"),
            ("able", "unable", "un-"),
            ("like", "dislike", "dis-"),
            ("agree", "disagree", "dis-"),
            ("write", "rewrite", "re-"),
            ("do", "redo", "re-"),
            ("care", "careful", "-ful"),
            ("use", "useful", "-ful"),
            ("beauty", "beautiful", "-ful"),
            ("happy", "happiness", "-ness"),
        ]
        
        for base, derived, affix in affix_rules[:count]:
            exercises.append(Exercise(
                type="词缀派生",
                question=f"{base} + {affix} = ?",
                options=[derived, base + "ed", base + "ing", base],
                answer=derived,
                word=base,
                explanation=f"前缀/后缀改变词义"
            ))
        
        return exercises
    
    def _generate_multi_meaning(self, count: int) -> List[Exercise]:
        """生成一词多义题"""
        exercises = []
        
        multi_meaning_words = [
            ("book", ["书", "预订"]),
            ("bank", ["银行", "河岸"]),
            ("light", ["灯", "轻的", "点燃"]),
            ("watch", ["手表", "观看"]),
            ("cool", ["凉爽的", "酷的"]),
            ("date", ["日期", "约会"]),
            ("fan", ["风扇", "粉丝"]),
        ]
        
        for word, meanings in multi_meaning_words[:count]:
            if len(meanings) < 2:
                continue
            correct = meanings[0]
            distractors = [m for m in meanings[1:] if m != correct]
            
            exercises.append(Exercise(
                type="一词多义",
                question=f"单词 '{word}' 在 'I need a {word}.' 中是什么意思？",
                options=[correct] + distractors + ["其他"],
                answer=correct,
                word=word,
                explanation=f"{word} 有多个意思"
            ))
        
        return exercises
    
    def _generate_phrase(self, count: int) -> List[Exercise]:
        """生成短语搭配题"""
        exercises = []
        
        phrases = [
            ("look", "look after", "照顾"),
            ("turn", "turn off", "关闭"),
            ("give", "give up", "放弃"),
            ("get", "get up", "起床"),
            ("take", "take care of", "照顾"),
            ("be good", "be good at", "擅长"),
            ("be interested", "be interested in", "对...感兴趣"),
            ("arrive", "arrive in/at", "到达"),
        ]
        
        for base, phrase, meaning in phrases[:count]:
            exercises.append(Exercise(
                type="短语搭配",
                question=f"'{phrase}' 的意思是：{meaning}",
                options=[
                    phrase,
                    base + " on",
                    base + " out",
                    base + " to"
                ],
                answer=phrase,
                word=phrase,
                explanation="动词短语需要整体记忆"
            ))
        
        return exercises
    
    def _generate_chinese_meaning(self, count: int) -> List[Exercise]:
        """生成中文释义题"""
        exercises = []
        
        for word in self.vocab_data[:count]:
            meaning = word.get('meaning', '').split('。')[0]
            if not meaning:
                continue
            
            exercises.append(Exercise(
                type="中文释义",
                question=f"'{word}' 的中文意思是：",
                options=[],
                answer=meaning,
                word=word['word'],
                explanation=word.get('hint', '')
            ))
        
        return exercises
    
    def _generate_distractors(self, correct: str, similar: str, mode: str) -> List[str]:
        """生成干扰选项"""
        options = [correct, similar]
        
        # 添加更多干扰
        if len(correct) > 3:
            wrong1 = correct[:-1] + chr(ord(correct[-1]) + 1)
            wrong2 = "a" + correct[1:]
        else:
            wrong1 = correct + "e"
            wrong2 = correct + "s"
        
        options.extend([wrong1, wrong2])
        random.shuffle(options)
        
        return options[:4]
    
    def to_json(self, exercises: List[Exercise]) -> str:
        """转换为 JSON 格式"""
        return json.dumps([
            {
                "type": e.type,
                "question": e.question,
                "options": e.options,
                "answer": e.answer,
                "word": e.word,
                "explanation": e.explanation
            }
            for e in exercises
        ], ensure_ascii=False, indent=2)


def demo():
    """演示"""
    generator = ExerciseGenerator('data/vocabularbank.json')
    
    print("=" * 60)
    print("📝 题型生成器演示")
    print("=" * 60)
    
    # 生成各类题型
    exercises = generator.generate_exercises(count=15, types=[
        "形近词辨析", "同音词选择", "单词拼写", "词缀派生", "一词多义"
    ])
    
    for ex in exercises:
        print(f"\n【{ex.type}】")
        print(f"题目: {ex.question}")
        if ex.options:
            for i, opt in enumerate(ex.options):
                print(f"   {chr(65+i)}. {opt}")
        print(f"答案: {ex.answer}")
    
    print("\n" + "=" * 60)
    print(f"✅ 生成了 {len(exercises)} 道练习题")
    print("=" * 60)


if __name__ == "__main__":
    demo()
