import os
import re
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化客户端 (支持 DeepSeek)
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# 1. 定义工具 (Tools)
def get_planet_mass(planet):
    """查询行星质量 (模拟数据库)"""
    planet = planet.lower().strip()
    if planet == "earth":
        return 5.972e24
    elif planet == "mars":
        return 6.39e23
    elif planet == "jupiter":
        return 1.898e27
    else:
        return "Unknown planet"

def calculate(expression):
    """执行简单的数学计算"""
    try:
        # 安全性警告: eval 在生产环境中极度危险，仅用于演示
        return eval(expression)
    except Exception as e:
        return str(e)

# 工具映射表
tools = {
    "get_planet_mass": get_planet_mass,
    "calculate": calculate
}

# 2. 定义 ReAct Prompt 模板
REACT_PROMPT = """
Answer the following questions as best you can. You have access to the following tools:

get_planet_mass: useful for when you need to get the mass of a planet. Input should be a planet name (e.g., Earth, Mars).
calculate: useful for when you need to answer questions about math. Input should be a mathematical expression.

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [get_planet_mass, calculate]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {question}
"""

class ReActAgent:
    def __init__(self, model="deepseek-chat", max_steps=5):
        self.model = model
        self.max_steps = max_steps

    def run(self, question):
        # 初始化 Prompt
        prompt = REACT_PROMPT.format(question=question)
        print(f"\n[System] Start ReAct Loop for: {question}")
        
        step = 0
        while step < self.max_steps:
            step += 1
            print(f"\n--- Step {step} ---")
            
            # 1. 调用 LLM 生成 Thought 和 Action
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                stop=["Observation:"] # 关键：让模型在生成 Observation 之前停下来，由我们来执行
            )
            
            output = response.choices[0].message.content
            print(f"[LLM Output]\n{output}")
            
            # 将模型的输出追加到 Prompt 中
            prompt += output

            # 2. 解析 LLM 输出，查找 Action
            # 正则匹配 Action: xxx 和 Action Input: xxx
            action_match = re.search(r"Action: ([\w_]+)", output)
            action_input_match = re.search(r"Action Input: (.*)", output)

            # 如果找到了 Final Answer，任务结束
            if "Final Answer:" in output:
                return output.split("Final Answer:")[1].strip()
            
            # 如果没有 Action，可能出错了或者模型还在思考
            if not action_match or not action_input_match:
                print("[System] No action found, waiting for next step...")
                continue

            action = action_match.group(1).strip()
            action_input = action_input_match.group(1).strip()
            
            # 3. 执行工具 (Action)
            print(f"[System] Executing Tool: {action} with Input: {action_input}")
            
            if action in tools:
                tool_func = tools[action]
                try:
                    observation = str(tool_func(action_input))
                except Exception as e:
                    observation = f"Error: {e}"
            else:
                observation = f"Error: Tool {action} not found"
            
            print(f"[System] Observation: {observation}")

            # 4. 将 Observation 追加回 Prompt，进入下一轮循环
            prompt += f"\nObservation: {observation}\n"

        return "Agent stopped due to max steps limit."

if __name__ == "__main__":
    # 从环境变量读取模型名称，默认为 deepseek-chat
    model_name = os.getenv("LLM_MODEL", "deepseek-chat")
    agent = ReActAgent(model=model_name)
    
    # 测试问题：地球的质量是火星的多少倍？
    # 这个任务需要：
    # 1. 查询地球质量
    # 2. 查询火星质量
    # 3. 计算比值
    question = "What is the ratio of Earth's mass to Mars's mass?"
    final_answer = agent.run(question)
    
    print(f"\n====== Final Answer ======\n{final_answer}")
