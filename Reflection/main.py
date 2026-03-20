import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class ReflectionAgent:
    def __init__(self, model: str, max_rounds: int = 3, target_score: int = 8) -> None:
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
        )
        self.model = model
        self.max_rounds = max_rounds
        self.target_score = target_score

    def _chat(self, messages: list[Dict[str, str]], json_mode: bool = False) -> str:
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content or ""

    def generate_draft(self, task: str) -> str:
        return self._chat(
            [
                {
                    "role": "system",
                    "content": "你是一个严谨的助手，请给出完整、清晰、可执行的回答。",
                },
                {"role": "user", "content": task},
            ]
        )

    def reflect(self, task: str, draft: str) -> Dict[str, Any]:
        content = self._chat(
            [
                {
                    "role": "system",
                    "content": (
                        "你是审稿人。请严格按 JSON 输出。"
                        "字段包括: score(1-10整数), strengths(字符串数组),"
                        "issues(字符串数组), revision_instructions(字符串数组)。"
                        "必须返回合法 JSON 对象。"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"任务:\n{task}\n\n当前回答:\n{draft}\n\n"
                        "请评估并给出改进建议。"
                    ),
                },
            ],
            json_mode=True,
        )
        try:
            data = json.loads(content)
        except Exception:
            data = {
                "score": 5,
                "strengths": ["结构基本完整"],
                "issues": ["反思结果解析失败，需重新明确改进方向"],
                "revision_instructions": ["提升准确性与可执行性，补充关键细节"],
            }
        score = data.get("score", 5)
        if not isinstance(score, int):
            try:
                score = int(score)
            except Exception:
                score = 5
        data["score"] = max(1, min(score, 10))
        for key in ["strengths", "issues", "revision_instructions"]:
            if not isinstance(data.get(key), list):
                data[key] = [str(data.get(key, ""))]
        return data

    def revise(self, task: str, draft: str, reflection: Dict[str, Any]) -> str:
        return self._chat(
            [
                {
                    "role": "system",
                    "content": "你是改写专家，请严格根据审稿意见改进答案。",
                },
                {
                    "role": "user",
                    "content": (
                        f"任务:\n{task}\n\n当前回答:\n{draft}\n\n"
                        f"审稿意见(JSON):\n{json.dumps(reflection, ensure_ascii=False, indent=2)}\n\n"
                        "请输出改进后的完整答案。"
                    ),
                },
            ]
        )

    def run(self, task: str) -> Dict[str, Any]:
        draft = self.generate_draft(task)
        history: list[Dict[str, Any]] = []
        for round_idx in range(1, self.max_rounds + 1):
            review = self.reflect(task, draft)
            history.append(
                {
                    "round": round_idx,
                    "score": review["score"],
                    "strengths": review["strengths"],
                    "issues": review["issues"],
                }
            )
            print(f"\n=== Round {round_idx} Reflection ===")
            print(json.dumps(review, ensure_ascii=False, indent=2))
            if review["score"] >= self.target_score:
                return {
                    "final_answer": draft,
                    "rounds": round_idx,
                    "history": history,
                    "status": "accepted",
                }
            draft = self.revise(task, draft, review)
            print(f"\n=== Round {round_idx} Revised Answer ===")
            print(draft)
        return {
            "final_answer": draft,
            "rounds": self.max_rounds,
            "history": history,
            "status": "max_rounds_reached",
        }


def main() -> None:
    model = os.getenv("LLM_MODEL", "deepseek-chat")
    max_rounds = int(os.getenv("REFLECTION_MAX_ROUNDS", "3"))
    target_score = int(os.getenv("REFLECTION_TARGET_SCORE", "8"))
    task = os.getenv(
        "REFLECTION_TASK",
        "请写一份北京三日游攻略，包含预算、路线、注意事项和美食建议。",
    )
    agent = ReflectionAgent(model=model, max_rounds=max_rounds, target_score=target_score)
    result = agent.run(task)
    print("\n=== Final Result ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
