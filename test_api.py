# 第一次调用大模型 API（阿里云百炼版）
# 目标：发一句话给模型，把模型的回复打印出来
# 百炼提供 OpenAI 兼容接口，所以请求格式和调 OpenAI/DeepSeek 基本一样

import os
import requests


def load_api_key():
    """从同目录的 .env 文件里读取 API Key。

    Key 不写进代码，是为了以后把代码传到 GitHub 时不泄露。
    .env 文件会被 .gitignore 挡住，不会上传。
    """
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
if not api_key or api_key == "把你的Key粘贴到这里":
    print("还没有填 API Key：在 ai-dev 文件夹里建 .env 文件，写入一行 DASHSCOPE_API_KEY=你的Key")
    raise SystemExit

# 百炼的 OpenAI 兼容接口地址，模型用通义千问 qwen-plus
# 用控制台给你的业务空间专属域名（旧 dashscope 域名已进入维护状态）
url = "https://ws-2zvww5u92izkx7lj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}
data = {
    "model": "qwen-plus",
    "messages": [
        {"role": "system", "content": "你是一个乐于助人的助手。"},
        {"role": "user", "content": "你好，我是 wang，正在学 AI 应用开发。用一句话鼓励我。"},
    ],
    "stream": False,
}

print("正在请求百炼 qwen-plus ...")
response = requests.post(url, headers=headers, json=data, timeout=60)

print("HTTP 状态码：", response.status_code)
if response.status_code == 200:
    result = response.json()
    reply = result["choices"][0]["message"]["content"]
    print("模型回复：")
    print(reply)
else:
    print("请求失败，服务器返回：")
    print(response.text)
