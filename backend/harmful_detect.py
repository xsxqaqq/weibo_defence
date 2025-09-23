import os
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    # api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key = "sk-7c13e5b1058b44d791cfeba5cf00e83c"
)
# completion = client.chat.completions.create(
#     model="qwen3-coder-plus",
#     messages=[
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": "你是谁？"},
#     ],
#     stream=True
# )
# for chunk in completion:
#     print(chunk.choices[0].delta.content, end="", flush=True)
def detect_harmful(text):
    prompt = (
        "请判断下面这段微博内容是否存在有害信息（如谣言、攻击、违法等），"
        "如果有，请指出具体位置和类型，否则回复“无有害信息”。\n内容：" + text
    )
    completion = client.chat.completions.create(
        model="qwen3-coder-plus",
        messages=[
            {"role": "system", "content": "你是一个内容安全检测助手。"},
            {"role": "user", "content": prompt},
        ]
    )
    return completion.choices[0].message.content