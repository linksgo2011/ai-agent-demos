import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# 1. 定义可用的工具
def search(query):
    """模拟网络搜索"""
    print(f"\n[Tool] Searching for: {query}")
    if "weather" in query.lower() and "tokyo" in query.lower():
        return "Tokyo is currently sunny, 25°C. Wind 10km/h."
    elif "population" in query.lower() and "tokyo" in query.lower():
        return "Tokyo population is about 14 million."
    else:
        return "No specific information found."

def save_file(filename, content):
    """模拟保存文件"""
    print(f"\n[Tool] Saving to file '{filename}':\n{content[:50]}...")
    return f"File {filename} saved successfully."

# 工具映射
TOOLS = {
    "search": search,
    "save_file": save_file
}

# 2. 定义 Planning Agent 类
class PlanningAgent:
    def __init__(self, model="deepseek-chat"):
        self.model = model
    
    def generate_plan(self, goal):
        """让 LLM 将复杂目标分解为具体的步骤"""
        print(f"\n[Planner] Generating plan for: {goal}")
        
        system_prompt = """
        你是一个拥有规划能力的 AI 助手。
        你的任务是将用户的目标分解为一系列可执行的步骤。
        
        可用的工具:
        1. search(query): 搜索信息
        2. save_file(filename, content): 保存内容到文件
        3. ask_user(question): 询问用户 (如果不确定)
        
        请以 JSON 格式输出计划，格式如下:
        {
            "plan": [
                {
                    "step": 1,
                    "tool": "search",
                    "args": {"query": "search query here"},
                    "description": "搜索 xxx 信息"
                },
                {
                    "step": 2,
                    "tool": "save_file",
                    "args": {"filename": "output.txt", "content": "PLACEHOLDER_FROM_STEP_1"},
                    "description": "将结果保存到文件"
                }
            ]
        }
        注意: 如果下一步依赖上一步的结果，请在 args 中使用占位符或在执行阶段通过上下文合并。
        在这个简单的 Demo 中，我们假设执行器会把所有上下文传递给 LLM 来生成最终内容。
        """
        
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": goal}
            ],
            response_format={"type": "json_object"}
        )
        
        plan_json = response.choices[0].message.content
        print(f"[Planner] Plan Generated:\n{plan_json}")
        return json.loads(plan_json)

    def execute_plan(self, plan):
        """执行计划中的每一步"""
        context = ""  # 用于存储所有步骤的执行结果
        
        for step in plan.get("plan", []):
            tool_name = step["tool"]
            args = step["args"]
            description = step["description"]
            
            print(f"\n--- Executing Step {step['step']}: {description} ---")
            
            # 如果是生成内容的步骤，可能需要再次调用 LLM 来综合上下文
            # 这里为了演示简单 Planning 模式，我们增加一个逻辑：
            # 如果 args 中的 content 是占位符或者需要生成，我们调用 LLM 生成
            if tool_name == "save_file" and "PLACEHOLDER" in args.get("content", ""):
                print("[Executor] Generating content using LLM based on context...")
                generation_prompt = f"""
                基于以下上下文信息，生成一份完整的内容用于保存到文件。
                上下文: {context}
                
                要求: 内容要连贯、专业。
                """
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": generation_prompt}]
                )
                generated_content = response.choices[0].message.content
                args["content"] = generated_content
            
            # 执行工具
            if tool_name in TOOLS:
                try:
                    # 简单处理参数
                    if tool_name == "search":
                        result = TOOLS[tool_name](args["query"])
                    elif tool_name == "save_file":
                        result = TOOLS[tool_name](args["filename"], args["content"])
                    else:
                        result = "Unknown tool"
                    
                    print(f"[Executor] Result: {result}")
                    context += f"\nStep {step['step']} Result: {result}"
                    
                except Exception as e:
                    print(f"[Executor] Error: {e}")
            else:
                print(f"[Executor] Tool {tool_name} not found.")

if __name__ == "__main__":
    model_name = os.getenv("LLM_MODEL", "deepseek-chat")
    agent = PlanningAgent(model=model_name)
    
    # 用户目标：查一下东京的天气，然后写一篇关于东京旅行建议的博客保存下来
    user_goal = "Search for the current weather in Tokyo, and then write a travel blog post about Tokyo based on the weather, and save it to 'tokyo_travel.md'."
    
    # 1. 生成计划
    plan = agent.generate_plan(user_goal)
    
    # 2. 执行计划
    agent.execute_plan(plan)
