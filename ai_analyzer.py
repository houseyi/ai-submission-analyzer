import json
import re
from typing import Dict, Any

from openai import OpenAI

from config import AppConfig


class AIAnalyzer:
    def __init__(self, config: AppConfig):
        self.config = config
        self.client = OpenAI(
            api_key=config.model.api_key,
            base_url=config.model.base_url,
        )

    def _chat(self, system_prompt: str, user_prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.config.model.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.config.temperature,
        )
        return response.choices[0].message.content.strip()

    def _extract_json(self, text: str) -> Dict[str, Any]:
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            return json.loads(json_match.group())
        return {}

    def classify(self, content: str) -> str:
        categories = "、".join(self.config.categories)
        system_prompt = (
            f"你是一个事件分类专家。请将用户提交的事件归入以下类别之一：{categories}。"
            f"只输出类别名称，不要输出其他内容。"
        )
        result = self._chat(system_prompt, content)
        for cat in self.config.categories:
            if cat in result:
                return cat
        return "其他"

    def summarize(self, content: str) -> str:
        system_prompt = (
            "你是一个信息摘要专家。请将用户提交的事件描述浓缩为3-5句话的关键信息摘要。"
            "要求：1.保留核心事实（时间、地点、人物、事件）；2.去除冗余和情绪化表达；"
            "3.语言简洁客观；4.不超过200字。"
        )
        return self._chat(system_prompt, content)

    def extract_title(self, content: str) -> str:
        system_prompt = (
            "请为以下事件生成一个简洁的标题，不超过20字。"
            "只输出标题，不要输出其他内容。"
        )
        return self._chat(system_prompt, content)

    def assess_impact(self, content: str) -> Dict[str, Any]:
        system_prompt = (
            "你是一个社会事件影响评估专家。请对用户提交的事件进行热度评估。"
            "评估维度：1.影响人数（少/中/多）；2.传播潜力（低/中/高）；3.是否有类似先例（是/否）。"
            "请以JSON格式输出，格式如下：\n"
            '{"score": 数字1-10, "reason": "评估理由，100字以内", '
            '"affected_people": "影响人数级别", "spread_potential": "传播潜力级别", '
            '"has_precedent": "是否有先例"}\n'
            "只输出JSON，不要输出其他内容。"
        )
        result = self._chat(system_prompt, content)
        try:
            return self._extract_json(result)
        except (json.JSONDecodeError, Exception):
            return {
                "score": 5,
                "reason": "AI返回格式异常，默认中等热度",
                "affected_people": "中",
                "spread_potential": "中",
                "has_precedent": "未知",
            }

    def analyze(self, content: str) -> Dict[str, Any]:
        title = self.extract_title(content)
        category = self.classify(content)
        summary = self.summarize(content)
        impact = self.assess_impact(content)
        return {
            "title": title,
            "category": category,
            "summary": summary,
            "impact": impact,
        }
