import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List

# 加载环境变量
load_dotenv()

# 初始化客户端 (支持 DeepSeek 或 OpenAI)
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# 1. 使用 Pydantic 定义我们期望的数据结构 (Schema)
# 这在实际开发中非常有用，可以确保模型输出的数据符合我们的业务需求
class Experience(BaseModel):
    company: str = Field(description="公司名称")
    role: str = Field(description="担任的职位")
    years: int = Field(description="工作年限，如果文本中未提及则估算或填 0")

class UserProfile(BaseModel):
    name: str = Field(description="用户的姓名")
    age: int = Field(description="用户的年龄")
    skills: List[str] = Field(description="用户掌握的技能列表")
    experiences: List[Experience] = Field(description="工作经历列表")
    is_looking_for_job: bool = Field(description="是否正在寻找工作")

def extract_structured_data(text: str):
    print(f"\n[System] 正在从以下非结构化文本中提取数据:\n\"... {text} ...\"\n")
    
    # 2. 获取 Pydantic 模型的 JSON Schema
    schema = UserProfile.model_json_schema()
    
    # 3. 构建 Prompt，明确要求输出 JSON，并附带 Schema
    system_prompt = f"""
    你是一个数据提取助手。请从用户提供的文本中提取信息，并严格按照以下 JSON Schema 格式返回一个 JSON 对象。
    
    必须返回合法的 JSON 对象。
    
    JSON Schema 如下:
    {json.dumps(schema, indent=2, ensure_ascii=False)}
    """
    
    model_name = os.getenv("LLM_MODEL", "deepseek-chat")
    
    print("[System] 正在调用 LLM API (启用 JSON 模式)...")
    
    try:
        # 4. 调用 API，注意：response_format={"type": "json_object"} 是关键
        # 这会强制模型输出 JSON 格式（需要系统提示词中包含 "JSON" 字样）
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            response_format={"type": "json_object"}, 
            temperature=0.1 # 提取任务通常需要较低的温度以保持稳定性
        )
        
        # 获取返回的 JSON 字符串
        json_str = response.choices[0].message.content
        print("\n[LLM 原始输出 (JSON 字符串)]:")
        print(json_str)
        
        # 5. 验证和解析：将 JSON 字符串转换回 Pydantic 对象
        # 这一步可以确保 LLM 返回的字段类型完全符合我们的要求
        profile = UserProfile.model_validate_json(json_str)
        
        print("\n[Pydantic 对象解析成功!]")
        print(f"姓名: {profile.name}")
        print(f"年龄: {profile.age}")
        print(f"技能: {', '.join(profile.skills)}")
        print(f"求职状态: {'找工作中' if profile.is_looking_for_job else '暂不考虑'}")
        print("工作经历:")
        for exp in profile.experiences:
            print(f"  - {exp.company}: {exp.role} ({exp.years} 年)")
            
        return profile
        
    except Exception as e:
        print(f"\n[Error] 数据提取或解析失败: {e}")
        return None

if __name__ == "__main__":
    # 模拟一段非结构化的简历/自我介绍文本
    unstructured_text = (
        "大家好，我叫张三，今年 28 岁。我是一名后端开发工程师，"
        "主要使用 Python、Go 和 SQL。我之前在字节跳动做了 3 年的后端开发，"
        "后来去了腾讯做高级架构师，差不多待了 2 年。目前我已经离职，"
        "正在积极寻找新的工作机会，希望能找到 AI 相关的岗位。"
    )
    
    extract_structured_data(unstructured_text)
