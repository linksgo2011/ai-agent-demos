import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化 OpenAI 客户端
# 注意：考虑到你之前在 RAG 项目中使用了 DeepSeek，这里我预留了 base_url 的配置
# 如果使用官方 OpenAI，只需提供 OPENAI_API_KEY，注释掉 base_url
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL") # 如果不使用代理或 DeepSeek，可在 .env 中留空或注释
)

# 1. 定义本地函数 (Dummy Function)
# 在真实的业务场景中，这里可能是查询数据库、调用外部天气 API 或执行某个系统命令
def get_current_weather(location, unit="celsius"):
    """获取指定城市的当前天气"""
    print(f"\n[本地函数执行] 正在获取 {location} 的天气 (单位: {unit})...")
    
    # 模拟外部 API 的返回结果
    weather_info = {
        "location": location,
        "temperature": "未知",
        "unit": unit,
        "forecast": ["sunny", "windy"]
    }
    
    location_lower = location.lower()
    if "tokyo" in location_lower or "东京" in location_lower:
        weather_info["temperature"] = "10"
        weather_info["forecast"] = ["cloudy", "rain"]
    elif "san francisco" in location_lower or "旧金山" in location_lower:
        weather_info["temperature"] = "14"
        weather_info["forecast"] = ["sunny", "fog"]
    elif "paris" in location_lower or "巴黎" in location_lower:
        weather_info["temperature"] = "22"
        weather_info["forecast"] = ["sunny"]
    elif "beijing" in location_lower or "北京" in location_lower:
        weather_info["temperature"] = "25"
        weather_info["forecast"] = ["sunny", "clear"]
        
    return json.dumps(weather_info)

def run_conversation():
    # 2. 定义 Tools (向 LLM 描述我们可以提供哪些函数)
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_current_weather",
                "description": "获取指定城市的当前天气",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "城市或地区名称，例如：北京，旧金山，Paris",
                        },
                        "unit": {
                            "type": "string", 
                            "enum": ["celsius", "fahrenheit"],
                            "description": "温度单位，摄氏度或华氏度"
                        },
                    },
                    "required": ["location"],
                },
            },
        }
    ]

    # 用户输入
    messages = [{"role": "user", "content": "今天北京和巴黎的天气怎么样？"}]
    print(f"User: {messages[0]['content']}\n")

    # 3. 第一次 API 调用：让模型决定是否需要调用工具
    print("--> 发送请求给 LLM (第一次调用)...")
    # 如果使用 DeepSeek，请将 model 替换为 "deepseek-chat"
    model_name = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=tools,
            tool_choice="auto",  # auto 表示让模型自己决定是否调用函数
        )
    except Exception as e:
        print(f"API 调用失败，请检查你的 API Key 或网络设置。错误信息: {e}")
        return

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # 4. 检查模型是否决定调用函数
    if tool_calls:
        print(f"--> LLM 决定调用工具 (共 {len(tool_calls)} 个)")
        
        # 将 Assistant 的回复（包含 tool_calls 信息）追加到上下文中
        messages.append(response_message)

        # 定义一个字典，将模型返回的函数名映射到真实的本地 Python 函数
        available_functions = {
            "get_current_weather": get_current_weather,
        }

        # 5. 执行本地函数，并将结果追加到 messages 中
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_to_call = available_functions.get(function_name)
            
            if function_to_call:
                function_args = json.loads(tool_call.function.arguments)
                print(f"--> 准备调用: {function_name}, 参数: {function_args}")
                
                # 执行函数
                function_response = function_to_call(
                    location=function_args.get("location"),
                    unit=function_args.get("unit", "celsius"),
                )
                
                # 将函数执行的结果作为一个 tool 角色的 message 追加进去
                messages.append(
                    {
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": function_response,
                    }
                )

        # 6. 第二次 API 调用：将函数结果发给模型，获取最终回答
        print("\n--> 将函数执行结果返回给 LLM，生成最终回答 (第二次调用)...")
        second_response = client.chat.completions.create(
            model=model_name,
            messages=messages,
        )
        
        print("\n最终 Assistant 的回答:")
        print(second_response.choices[0].message.content)
    else:
        # 如果模型觉得不需要调用工具，直接输出回答
        print("\nAssistant 没有调用工具，直接回答:")
        print(response_message.content)

if __name__ == "__main__":
    run_conversation()
