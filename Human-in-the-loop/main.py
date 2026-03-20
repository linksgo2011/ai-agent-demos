import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def send_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    return {
        "ok": True,
        "message": "email sent",
        "to": to,
        "subject": subject,
        "preview": body[:120],
    }


TOOLS = {
    "send_email": send_email,
}


class HumanInTheLoopAgent:
    def __init__(self, model: str) -> None:
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
        )
        self.model = model

    def _chat_json(self, messages: list) -> Dict[str, Any]:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = response.choices[0].message.content or "{}"
        return json.loads(content)

    def _chat_text(self, messages: list) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
        )
        return response.choices[0].message.content or ""

    def plan_action(self, user_task: str) -> Dict[str, Any]:
        return self._chat_json(
            [
                {
                    "role": "system",
                    "content": (
                        "你是任务规划器。输出 JSON 对象，字段包含:"
                        "need_tool(boolean),tool(string),args(object),reason(string),"
                        "fallback_answer(string)。必须返回合法 JSON。"
                    ),
                },
                {"role": "user", "content": user_task},
            ]
        )

    def ask_human(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        print("\n=== Agent Plan ===")
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        print("\n请选择: [a] 批准执行  [e] 修改参数后执行  [r] 拒绝执行")
        choice = input("你的选择(a/e/r): ").strip().lower()
        if choice not in {"a", "e", "r"}:
            choice = "r"
        if choice == "e":
            raw = input("请输入新的 args(JSON): ").strip()
            try:
                plan["args"] = json.loads(raw)
            except Exception:
                pass
        return {"choice": choice, "plan": plan}

    def execute_tool(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        tool_name = plan.get("tool", "")
        args = plan.get("args", {})
        if tool_name not in TOOLS:
            return {"ok": False, "error": "tool not found"}
        try:
            result = TOOLS[tool_name](**args)
            return {"ok": True, "tool": tool_name, "result": result}
        except Exception as exc:
            return {"ok": False, "tool": tool_name, "error": str(exc)}

    def final_answer_after_tool(
        self, user_task: str, plan: Dict[str, Any], tool_result: Dict[str, Any]
    ) -> str:
        return self._chat_text(
            [
                {
                    "role": "system",
                    "content": "你是执行助手，请基于任务、计划和工具结果给用户最终答复。",
                },
                {
                    "role": "user",
                    "content": (
                        "任务:\n"
                        + user_task
                        + "\n\n计划:\n"
                        + json.dumps(plan, ensure_ascii=False, indent=2)
                        + "\n\n工具结果:\n"
                        + json.dumps(tool_result, ensure_ascii=False, indent=2)
                    ),
                },
            ]
        )

    def run(self, user_task: str) -> Dict[str, Any]:
        plan = self.plan_action(user_task)
        if not plan.get("need_tool", False):
            return {
                "status": "no_tool",
                "final_answer": plan.get("fallback_answer", "无需执行工具。"),
            }
        human_decision = self.ask_human(plan)
        choice = human_decision["choice"]
        selected_plan = human_decision["plan"]
        if choice == "r":
            return {
                "status": "rejected_by_human",
                "final_answer": selected_plan.get(
                    "fallback_answer", "用户拒绝了工具执行，任务未执行。"
                ),
            }
        tool_result = self.execute_tool(selected_plan)
        answer = self.final_answer_after_tool(user_task, selected_plan, tool_result)
        return {
            "status": "executed_with_human_approval",
            "plan": selected_plan,
            "tool_result": tool_result,
            "final_answer": answer,
        }


def main() -> None:
    model = os.getenv("LLM_MODEL", "deepseek-chat")
    user_task = os.getenv(
        "HITL_TASK",
        "请帮我给 team@example.com 发一封邮件，主题是项目进度同步，正文包含本周完成内容和下周计划。",
    )
    agent = HumanInTheLoopAgent(model=model)
    result = agent.run(user_task)
    print("\n=== Result ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
