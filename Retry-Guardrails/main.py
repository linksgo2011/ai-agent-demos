import json
import os
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class RetryGuardrailsAgent:
    def __init__(self, model: str, max_retries: int = 3) -> None:
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
        )
        self.model = model
        self.max_retries = max_retries

    def _call_model(self, task: str, feedback: str = "") -> str:
        system_prompt = (
            "你是一个输出结构化结果的助手。"
            "你必须返回合法 JSON，字段包括:"
            "title(string), summary(string), risk_level(string), actions(array[string])。"
            "risk_level 只能是 low, medium, high。"
        )
        user_prompt = f"任务:\n{task}\n"
        if feedback:
            user_prompt += f"\n上一次输出未通过校验，修正要求:\n{feedback}\n"
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        return response.choices[0].message.content or "{}"

    def _guardrails(self, content: str) -> Dict[str, Any]:
        errors: List[str] = []
        parsed: Dict[str, Any] = {}
        try:
            parsed = json.loads(content)
        except Exception:
            return {"passed": False, "errors": ["输出不是合法 JSON"], "data": {}}

        required_fields = ["title", "summary", "risk_level", "actions"]
        for field in required_fields:
            if field not in parsed:
                errors.append(f"缺少字段: {field}")

        if "title" in parsed and (not isinstance(parsed["title"], str) or not parsed["title"].strip()):
            errors.append("title 必须是非空字符串")

        if "summary" in parsed:
            if not isinstance(parsed["summary"], str):
                errors.append("summary 必须是字符串")
            elif len(parsed["summary"].strip()) < 20:
                errors.append("summary 太短，至少 20 个字符")

        if "risk_level" in parsed:
            if parsed["risk_level"] not in {"low", "medium", "high"}:
                errors.append("risk_level 必须是 low/medium/high")

        if "actions" in parsed:
            actions = parsed["actions"]
            if not isinstance(actions, list) or len(actions) < 2:
                errors.append("actions 必须是长度至少为 2 的数组")
            else:
                for index, item in enumerate(actions):
                    if not isinstance(item, str) or not item.strip():
                        errors.append(f"actions[{index}] 必须是非空字符串")

        banned_words = ["违法", "仇恨", "暴力"]
        text_blob = json.dumps(parsed, ensure_ascii=False)
        for word in banned_words:
            if word in text_blob:
                errors.append(f"命中敏感词: {word}")

        return {"passed": len(errors) == 0, "errors": errors, "data": parsed}

    def run(self, task: str) -> Dict[str, Any]:
        logs: List[Dict[str, Any]] = []
        feedback = ""
        for attempt in range(1, self.max_retries + 1):
            raw = self._call_model(task, feedback)
            check = self._guardrails(raw)
            entry = {
                "attempt": attempt,
                "raw_output": raw,
                "passed": check["passed"],
                "errors": check["errors"],
            }
            logs.append(entry)
            print(f"\n=== Attempt {attempt} ===")
            print(json.dumps(entry, ensure_ascii=False, indent=2))
            if check["passed"]:
                return {
                    "status": "success",
                    "attempts_used": attempt,
                    "result": check["data"],
                    "logs": logs,
                }
            feedback = "；".join(check["errors"])
        return {
            "status": "failed_after_retries",
            "attempts_used": self.max_retries,
            "result": {},
            "logs": logs,
        }


def main() -> None:
    model = os.getenv("LLM_MODEL", "deepseek-chat")
    max_retries = int(os.getenv("RG_MAX_RETRIES", "3"))
    task = os.getenv(
        "RG_TASK",
        "请生成一份线上发布变更评估，包含标题、摘要、风险等级和至少两条行动建议。",
    )
    agent = RetryGuardrailsAgent(model=model, max_retries=max(1, max_retries))
    result = agent.run(task)
    print("\n=== Retry-Guardrails Final Result ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
