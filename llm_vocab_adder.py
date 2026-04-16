#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM Vocabulary Generator - 利用 LLM 添加词汇
支持用户相关的词汇表管理
"""

import json
import os
import sys
from typing import Dict, List, Optional, Set
from dataclasses import dataclass

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vocabularbank import VocabularyBank
from grade_vocabulary import GradeVocabulary, get_student_grade_from_file
from student_vocabulary import StudentVocabularyManager, init_student_vocabulary_from_grade


@dataclass
class VocabEntry:
    """词汇条目"""
    word: str
    meaning: str
    hint: str = ""
    similar: str = ""
    common_error: str = ""
    category: str = "high_frequency"


class LLMVocabGenerator:
    """LLM 词汇生成器 - 支持 OpenAI / DeepSeek"""

    SYSTEM_PROMPT = """你是一个专业的英语教师，擅长分析单词的易错点和记忆技巧。
请为给定的单词生成一个标准词汇条目。

输出格式要求（JSON）：
{
    "word": "单词",
    "meaning": "词性. 中文意思",
    "hint": "记忆口诀/联想提示（简短好记）",
    "similar": "形近词（如果没有则为空字符串）",
    "common_error": "常见错误拼写（如果没有则为空字符串）",
    "category": "similar_form|high_frequency|basic"
}

分类规则：
- similar_form: 有明显形近词容易混淆的单词
- high_frequency: 高频出现但拼写容易错的单词
- basic: 基础词汇

请确保：
1. hint 要简短好记，包含记忆技巧
2. similar 和 common_error 要真实存在
3. category 判断准确"""

    USER_PROMPT_TEMPLATE = """请为以下单词生成词汇条目：

单词: {word}

要求：
1. 分析这个单词的易错点
2. 找出形近词（如果有）
3. 预测常见错误拼写（如果有）
4. 给出记忆口诀

只输出JSON，不要其他内容。"""

    BATCH_PROMPT = """你是一个专业的英语教师，擅长分析单词的易错点和记忆技巧。

请为以下单词列表生成词汇条目。输出格式要求（JSON数组）：
[
    {{
        "word": "单词1",
        "meaning": "词性. 中文意思",
        "hint": "记忆口诀/联想提示",
        "similar": "形近词（如果没有则为空字符串）",
        "common_error": "常见错误拼写（如果没有则为空字符串）",
        "category": "similar_form|high_frequency|basic"
    }},
    // 更多单词...
]

单词列表：
{words}

请确保：
1. 每个单词都有完整的条目
2. hint 要简短好记
3. 分类要准确
4. 只输出JSON数组，不要其他内容"""

    # API 配置
    PROVIDERS = {
        "openai": {
            "api_base": "https://api.openai.com/v1",
            "default_model": "gpt-3.5-turbo"
        },
        "deepseek": {
            "api_base": "https://api.deepseek.com",
            "default_model": "deepseek-chat"
        }
    }

    def __init__(self, api_key: str = None, provider: str = "deepseek"):
        self.provider = provider
        self.api_key = api_key or os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
        
        if provider == "deepseek":
            config = self.PROVIDERS["deepseek"]
            self.api_base = os.environ.get("DEEPSEEK_API_BASE", config["api_base"])
            self.model = os.environ.get("DEEPSEEK_MODEL", config["default_model"])
        else:
            config = self.PROVIDERS["openai"]
            self.api_base = os.environ.get("OPENAI_API_BASE", config["api_base"])
            self.model = os.environ.get("OPENAI_MODEL", config["default_model"])

    def _call_llm(self, messages: List[Dict]) -> str:
        """调用 LLM API"""
        if not self.api_key:
            if self.provider == "deepseek":
                raise ValueError("需要设置 DEEPSEEK_API_KEY 环境变量")
            else:
                raise ValueError("需要设置 OPENAI_API_KEY 环境变量")

        import urllib.request
        import urllib.error

        data = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        req = urllib.request.Request(
            self.api_base + "/chat/completions",
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            raise RuntimeError(f"API调用失败: {e.code} - {error_body}")
        except Exception as e:
            raise RuntimeError(f"API调用失败: {str(e)}")

    def generate_entry(self, word: str) -> Optional[VocabEntry]:
        """为单个单词生成词汇条目"""
        print(f"\n🤖 正在分析单词: {word}")

        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": self.USER_PROMPT_TEMPLATE.format(word=word)}
        ]

        try:
            response = self._call_llm(messages)
            return self._parse_response(response)
        except Exception as e:
            print(f"❌ 生成失败: {e}")
            return None

    BATCH_SIZE = 10  # 每批处理10个单词

    def generate_entries(self, words: List[str]) -> List[VocabEntry]:
        """批量生成词汇条目（分批处理避免超时）"""
        print(f"\n🤖 正在批量分析 {len(words)} 个单词...")

        all_entries = []
        for i in range(0, len(words), self.BATCH_SIZE):
            batch = words[i:i + self.BATCH_SIZE]
            batch_num = i // self.BATCH_SIZE + 1
            total_batches = (len(words) + self.BATCH_SIZE - 1) // self.BATCH_SIZE
            print(f"📦 处理批次 {batch_num}/{total_batches} ({len(batch)} 个单词)")

            words_str = "\n".join(f"- {w}" for w in batch)
            messages = [
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": self.BATCH_PROMPT.format(words=words_str)}
            ]

            try:
                response = self._call_llm(messages)
                entries = self._parse_batch_response(response)
                all_entries.extend(entries)
                print(f"✅ 批次 {batch_num} 完成: {len(entries)} 个")
            except Exception as e:
                print(f"❌ 批次 {batch_num} 失败: {e}")

        print(f"\n🎉 批量生成完成: {len(all_entries)}/{len(words)} 个词汇")
        return all_entries

    def _parse_response(self, response: str) -> Optional[VocabEntry]:
        """解析 LLM 响应"""
        try:
            text = response.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()
            data = json.loads(text)
            return VocabEntry(**data)
        except json.JSONDecodeError:
            return self._manual_parse(response)

    def _parse_batch_response(self, response: str) -> List[VocabEntry]:
        """解析批量 LLM 响应"""
        entries = []
        try:
            text = response.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()
            data = json.loads(text)
            if isinstance(data, list):
                for item in data:
                    try:
                        entries.append(VocabEntry(**item))
                    except Exception as e:
                        print(f"⚠️ 跳过无效条目: {item}, 错误: {e}")
            return entries
        except json.JSONDecodeError:
            print(f"⚠️ JSON解析失败")
            return []

    def _manual_parse(self, text: str) -> Optional[VocabEntry]:
        """手动解析响应（备用方案）"""
        import re

        word_match = re.search(r'"word"\s*:\s*"([^"]+)"', text)
        meaning_match = re.search(r'"meaning"\s*:\s*"([^"]+)"', text)
        hint_match = re.search(r'"hint"\s*:\s*"([^"]+)"', text)
        similar_match = re.search(r'"similar"\s*:\s*"([^"]+)"', text)
        error_match = re.search(r'"common_error"\s*:\s*"([^"]+)"', text)
        cat_match = re.search(r'"category"\s*:\s*"([^"]+)"', text)

        if word_match and meaning_match:
            return VocabEntry(
                word=word_match.group(1),
                meaning=meaning_match.group(1),
                hint=hint_match.group(1) if hint_match else "",
                similar=similar_match.group(1) if similar_match else "",
                common_error=error_match.group(1) if error_match else "",
                category=cat_match.group(1) if cat_match else "high_frequency"
            )
        return None


class VocabBankManager:
    """全局词汇库管理器"""

    def __init__(self):
        self.bank = VocabularyBank()

    def backup(self):
        """备份"""
        import shutil
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vocabularbank.json")
        dst = src + ".bak"
        shutil.copy(src, dst)
        print(f"✅ 已备份到 vocabularbank.json.bak")

    def restore(self):
        """恢复"""
        import shutil
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vocabularbank.json.bak")
        dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vocabularbank.json")
        if os.path.exists(src):
            shutil.copy(src, dst)
            print(f"✅ 已从备份恢复")

    def get_existing_words(self) -> Set[str]:
        """获取已存在的词汇"""
        return self.bank.get_all_word_strings()

    def add_entry(self, entry: VocabEntry, dry_run: bool = False) -> bool:
        """添加词汇条目"""
        print(f"\n📝 词汇条目:")
        print(f"   单词: {entry.word}")
        print(f"   意思: {entry.meaning}")
        print(f"   口诀: {entry.hint}")
        if entry.similar:
            print(f"   形近词: {entry.similar}")
        if entry.common_error:
            print(f"   常见错误: {entry.common_error}")
        print(f"   分类: {entry.category}")

        if dry_run:
            print("   [dry_run 模式，不保存]")
            return True

        word_data = {
            "word": entry.word,
            "meaning": entry.meaning,
            "hint": entry.hint,
            "category": entry.category,
        }
        if entry.similar:
            word_data["similar"] = entry.similar
        if entry.common_error:
            word_data["common_error"] = entry.common_error

        success = self.bank.add_word(word_data)
        if success:
            print(f"✅ 已添加到全局词汇库")
        return success

    def add_entries(self, entries: List[VocabEntry], dry_run: bool = False) -> int:
        """批量添加词汇"""
        count = 0
        for entry in entries:
            if self.add_entry(entry, dry_run=dry_run):
                count += 1
        return count

    def preview_changes(self, entries: List[VocabEntry]):
        """预览变更"""
        print("\n" + "="*60)
        print("📋 变更预览")
        print("="*60)

        by_category = {}
        for entry in entries:
            if entry.category not in by_category:
                by_category[entry.category] = []
            by_category[entry.category].append(entry)

        for cat, cat_entries in by_category.items():
            print(f"\n【{cat}】({len(cat_entries)} 个)")
            for e in cat_entries:
                print(f"  • {e.word} - {e.meaning}")

        print("\n" + "="*60)


class StudentVocabManager:
    """学生词汇表管理器（简化封装）"""

    def __init__(self):
        self.manager = StudentVocabularyManager()

    def list_students(self):
        """列出所有学生"""
        return self.manager.list_students()

    def get_student_stats(self, student_id: str) -> Dict:
        """获取学生学习统计"""
        return self.manager.get_learning_stats(student_id)

    def init_from_grade(self, student_id: str, grade: str) -> int:
        """从年级词汇表初始化学生词汇"""
        return init_student_vocabulary_from_grade(student_id, grade)

    def add_words(self, student_id: str, words: List[str]) -> int:
        """向学生词汇表添加单词"""
        return self.manager.add_vocabulary_batch(student_id, words)


def interactive_mode():
    """交互式添加词汇"""
    print("\n" + "="*60)
    print("📚 LLM 词汇添加工具 (用户相关)")
    print("="*60)

    generator = LLMVocabGenerator()
    global_manager = VocabBankManager()
    student_manager = StudentVocabManager()

    # 检查 API
    if not generator.api_key:
        if generator.provider == "deepseek":
            print("\n❌ 错误: 需要设置 DEEPSEEK_API_KEY 环境变量")
            print("   export DEEPSEEK_API_KEY='your-api-key'")
        else:
            print("\n❌ 错误: 需要设置 OPENAI_API_KEY 环境变量")
            print("   export OPENAI_API_KEY='your-api-key'")
        return

    # 学生选择
    students = student_manager.list_students()
    if not students:
        print("\n📋 还没有学生，请先创建")
        name = input("学生姓名: ").strip()
        grade = input("年级 (如: 初一): ").strip() or "初一"
        student = student_manager.manager.create_student(name, grade)
        print(f"\n✅ 创建成功: {student.name} ({student.grade})")
    else:
        print("\n📋 选择学生:")
        for i, s in enumerate(students, 1):
            stats = student_manager.get_student_stats(s.id)
            print(f"   {i}. {s.name} ({s.grade}) - 词汇表: {stats.get('total_vocabulary', 0)} 个")

        choice = input("\n选择编号 (默认1): ").strip()
        if not choice:
            choice = "1"

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(students):
                student = students[idx]
            else:
                student = students[0]
        except ValueError:
            student = students[0]

    print(f"\n👤 当前学生: {student.name} ({student.grade})")
    stats = student_manager.get_student_stats(student.id)
    print(f"📊 词汇表: {stats.get('total_vocabulary', 0)} 个")

    while True:
        print("\n" + "-"*60)
        print("请选择操作:")
        print("  1. 初始化词汇表（从年级词汇导入）")
        print("  2. 添加新单词到全局词汇库")
        print("  3. 批量添加单词到全局词汇库")
        print("  4. 查看词汇库统计")
        print("  5. 退出")
        choice = input("\n请输入选项: ").strip()

        if choice == "5":
            print("\n👋 再见!")
            break

        if choice == "1":
            # 初始化词汇表
            print(f"\n📥 正在从 {student.grade} 词汇表导入...")
            count = student_manager.init_from_grade(student.id, student.grade)
            print(f"✅ 成功导入 {count} 个词汇")
            stats = student_manager.get_student_stats(student.id)
            print(f"   当前词汇表: {stats.get('total_vocabulary', 0)} 个")

        elif choice == "2":
            # 添加单个单词
            word = input("请输入单词: ").strip()
            if not word:
                continue

            entry = generator.generate_entry(word)
            if entry:
                global_manager.preview_changes([entry])
                global_manager.backup()

                confirm = input("\n确认添加到全局词汇库? (y/n): ").strip().lower()
                if confirm == 'y':
                    if global_manager.add_entry(entry):
                        # 同时添加到学生词汇表
                        student_manager.add_words(student.id, [entry.word])
                        print(f"✅ 已添加并关联到 {student.name} 的词汇表")

        elif choice == "3":
            # 批量添加
            print("请输入单词列表 (用逗号分隔):")
            words_input = input("> ").strip()
            if not words_input:
                continue

            words = [w.strip() for w in words_input.split(",") if w.strip()]
            if len(words) > 20:
                print("⚠️ 建议一次不超过20个单词")
                continue

            entries = generator.generate_entries(words)
            if entries:
                global_manager.preview_changes(entries)
                global_manager.backup()

                confirm = input("\n确认添加? (y/n): ").strip().lower()
                if confirm == 'y':
                    count = global_manager.add_entries(entries)
                    added_words = [e.word for e in entries]
                    student_manager.add_words(student.id, added_words)
                    print(f"✅ 成功添加 {count} 个词汇到全局词汇库")
                    print(f"   已同步到 {student.name} 的词汇表")

        elif choice == "4":
            # 查看统计
            bank = VocabularyBank()
            print(f"\n📚 全局词汇库统计:")
            print(f"   总词汇量: {bank.get_word_count()} 个")
            print(f"   分类: {bank.get_categories()}")

            for cat in bank.get_categories():
                words = bank.get_words_by_category(cat)
                print(f"   - {cat}: {len(words)} 个")

            print(f"\n📊 {student.name} 学习统计:")
            print(f"   词汇表总数: {stats.get('total_vocabulary', 0)}")
            print(f"   按分类: {stats.get('by_category', {})}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="LLM 词汇添加工具")
    parser.add_argument("--grade", "-g", type=str, help="指定年级")
    parser.add_argument("--list-grades", action="store_true", help="显示支持的年级列表")
    parser.add_argument("--stats", action="store_true", help="显示词汇库统计")
    parser.add_argument("--dry-run", action="store_true", help="只预览不保存")
    args = parser.parse_args()

    if args.list_grades:
        print("\n📚 支持的年级:")
        gv = GradeVocabulary()
        for grade in gv.get_all_grades():
            words = gv.get_grade_words(grade)
            desc = gv.get_grade_description(grade)
            print(f"   {grade} ({desc}): {len(words)} 个词汇")
        return

    if args.stats:
        bank = VocabularyBank()
        print(f"\n📚 全局词汇库统计:")
        print(f"   总词汇量: {bank.get_word_count()} 个")
        for cat in bank.get_categories():
            words = bank.get_words_by_category(cat)
            print(f"   - {cat}: {len(words)} 个")

        student_manager = StudentVocabManager()
        students = student_manager.list_students()
        if students:
            print(f"\n📊 学生词汇表:")
            for s in students:
                stats = student_manager.get_student_stats(s.id)
                print(f"   {s.name} ({s.grade}): {stats.get('total_vocabulary', 0)} 个词汇")
        return

    generator = LLMVocabGenerator()

    if not generator.api_key:
        if generator.provider == "deepseek":
            print("❌ 需要设置 DEEPSEEK_API_KEY 环境变量")
        else:
            print("❌ 需要设置 OPENAI_API_KEY 环境变量")
        sys.exit(1)

    grade = args.grade or get_student_grade_from_file()
    print(f"\n📖 目标年级: {grade}")

    gv = GradeVocabulary()
    grade_words = gv.get_grade_words(grade)
    print(f"📚 年级词汇: {len(grade_words)} 个")

    bank = VocabularyBank()
    existing = bank.get_all_word_strings()
    new_words = [w for w in grade_words if w.lower() not in existing]
    print(f"📦 需新增词汇: {len(new_words)} 个")

    if not new_words:
        print("\n✅ 所有词汇已存在于全局词汇库")
        return

    # 批量生成
    entries = generator.generate_entries(new_words)

    if entries:
        global_manager = VocabBankManager()
        global_manager.preview_changes(entries)

        if args.dry_run:
            print("\n[ dry-run 模式，不保存 ]")
        else:
            global_manager.backup()
            confirm = input("\n确认添加到全局词汇库? (y/n): ").strip().lower()
            if confirm == 'y':
                count = global_manager.add_entries(entries)
                print(f"✅ 成功添加 {count} 个词汇!")


if __name__ == "__main__":
    main()
