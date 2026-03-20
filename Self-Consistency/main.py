import json
import os
from collections import Counter
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class SelfConsistencyAgent:
    def __init__(self, model: str, samples: int = 5, temperature: float = 0.8) -> None:
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
        )
        self.model = model
        self.samples = samples
        self.temperature = temperature

    def _normalize(self, answer: str) -> str:
        return " ".join(answer.strip().lower().split())

    def sample_once(self, question: str, index: int) -> Dict[str, Any]:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是推理助手。请返回 JSON 对象，字段为 reasoning 和 final_answer。"
                        "必须返回合法 JSON。"
                    ),
                },
                {"role": "user", "content": question},
            ],
            response_format={"type": "json_object"},
            temperature=self.temperature,
        )
        content = response.choices[0].message.content or "{}"
        try:
            data = json.loads(content)
        except Exception:
            data = {"reasoning": "解析失败", "final_answer": ""}
        reasoning = str(data.get("reasoning", "")).strip()
        final_answer = str(data.get("final_answer", "")).strip()
        return {
            "sample_id": index,
            "reasoning": reasoning,
            "final_answer": final_answer,
            "normalized_answer": self._normalize(final_answer),
        }

    def solve(self, question: str) -> Dict[str, Any]:
        results: List[Dict[str, Any]] = []
        for idx in range(1, self.samples + 1):
            item = self.sample_once(question, idx)
            results.append(item)
            print(f"\n=== Sample {idx} ===")
            print(json.dumps(item, ensure_ascii=False, indent=2))
        votes = Counter(
            [item["normalized_answer"] for item in results if item["normalized_answer"]]
        )
        if not votes:
            return {
                "question": question,
                "status": "failed",
                "final_answer": "没有收敛到有效答案。",
                "results": results,
            }
        best_normalized, best_count = votes.most_common(1)[0]
        chosen = next(
            (item for item in results if item["normalized_answer"] == best_normalized),
            results[0],
        )
        vote_table = [
            {"normalized_answer": key, "votes": value}
            for key, value in votes.most_common()
        ]
        return {
            "question": question,
            "status": "success",
            "samples": self.samples,
            "temperature": self.temperature,
            "vote_table": vote_table,
            "final_answer": chosen["final_answer"],
            "winning_votes": best_count,
            "results": results,
        }


def main() -> None:
    model = os.getenv("LLM_MODEL", "deepseek-chat")
    samples = int(os.getenv("SC_SAMPLES", "5"))
    temperature = float(os.getenv("SC_TEMPERATURE", "0.8"))
    question = os.getenv(
        "SC_QUESTION",
        "一个班有 30 名同学，男生人数是女生人数的 2 倍，男生和女生各多少人？",
    )
    agent = SelfConsistencyAgent(
        model=model,
        samples=max(3, samples),
        temperature=max(0.0, min(temperature, 1.5)),
    )
    result = agent.solve(question)
    print("\n=== Self-Consistency Final Result ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
