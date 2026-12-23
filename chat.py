# 多轮对话版：能连续聊天，模型记得上下文
# 关键概念：模型本身没有记忆，所谓"记得"是每次把整个 messages 列表重新发过去

import os
import requests


def load_api_key():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return None
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("DASHSCOPE_API_KEY="):
                return line.split("=", 1)[1].strip()
    return None


api_key = load_api_key()
if not api_key:
    print("还没有填 API Key：在 ai-dev 文件夹里建 .env 文件，写入一行 DASHSCOPE_API_KEY=你的Key")
    raise SystemExit

url = "https://ws-2zvww5u92izkx7lj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}

# messages 就是对话记录：system 是给模型的人设，之后每轮把 user 和 assistant 的话都追加进去
messages = [
    {"role": "system", "content": "你是一个乐于助人的助手，回答简洁。"},
]

print("开始聊天，输入 quit 退出")
while True:
    user_input = input("\n你：").strip()
    if user_input.lower() in ("quit", "exit", "退出"):
        print("再见")
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})

    data = {"model": "qwen-plus", "messages": messages, "stream": False}
    response = requests.post(url, headers=headers, json=data, timeout=60)

    if response.status_code != 200:
        print("请求失败：", response.status_code)
        print(response.text)
        messages.pop()  # 失败的这轮不记进历史
        continue

    reply = response.json()["choices"][0]["message"]["content"]
    print("模型：", reply)
    messages.append({"role": "assistant", "content": reply})
