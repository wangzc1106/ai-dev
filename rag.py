# rag.py —— 最小 RAG：先检索，再生成
# 链路：读资料 -> 按标题切块 -> 关键词检索 top3 -> 拼 prompt -> qwen-plus 带出处回答
# 只用标准库 + requests，不装新库。资料外问题要求模型拒答，不许编造。

import re
from pathlib import Path

import requests

BASE_DIR = Path(__file__).parent
COURSE_PATH = BASE_DIR / "data" / "course.md"
ENV_PATH = BASE_DIR / ".env"
API_URL = (
    "https://ws-2zvww5u92izkx7lj.cn-beijing.maas.aliyuncs.com"
    "/compatible-mode/v1/chat/completions"
)
MODEL = "qwen-plus"
TOP_K = 3


def load_api_key():
    """从 .env 读取 DASHSCOPE_API_KEY。Key 只进 .env，不写进代码。"""
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("DASHSCOPE_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError(".env 里没找到 DASHSCOPE_API_KEY")


def split_chunks(text):
    """按 Markdown 二级标题切块：一个小节 = 一个块，标题就是出处。"""
    chunks = []
    title = "前言"
    lines = []
    for line in text.splitlines():
        if line.startswith("## "):
            if lines:
                chunks.append({"title": title, "content": "\n".join(lines).strip()})
            title = line[3:].strip()
            lines = [line]
        else:
            lines.append(line)
    if lines:
        chunks.append({"title": title, "content": "\n".join(lines).strip()})
    # 丢掉前言和太短的块，只留正式小节
    return [c for c in chunks if c["title"] != "前言" and len(c["content"]) > 80]


def question_terms(question):
    """把问题拆成检索词：英文单词 + 中文双字组合（如「切块」「重叠」）。

    中文没有空格分词，双字组合是最简单的近似：问题里相邻两个汉字
    在资料块里出现得越多，说明越相关。
    """
    terms = re.findall(r"[a-zA-Z_][a-zA-Z0-9_.]*", question.lower())
    han = re.findall(r"[\u4e00-\u9fff]", question)
    terms += ["".join(pair) for pair in zip(han, han[1:])]
    return terms


def retrieve(question, chunks, top_k=TOP_K):
    """关键词检索：数每个块命中了多少检索词，取分数最高的 top_k 个。"""
    terms = question_terms(question)
    scored = []
    for chunk in chunks:
        content = chunk["content"].lower()
        score = sum(content.count(term) for term in terms)
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_k]


def ask_model(question, hits, api_key):
    """把检索到的块编号拼进 prompt，要求只根据资料回答并标注出处。"""
    materials = "\n\n".join(
        f"[{i}]（出处：{chunk['title']}）\n{chunk['content']}"
        for i, (_, chunk) in enumerate(hits, start=1)
    )
    system = (
        "你是 AI 应用开发课程的学习答疑助手。"
        "只根据下面给定的资料回答，回答时标注引用编号如 [1]。"
        "资料里没有的内容，明确回答「资料中未提及」，不要编造。"
    )
    user = f"资料：\n{materials}\n\n问题：{question}"
    response = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        },
        timeout=60,
    )
    if response.status_code != 200:
        return f"API 调用失败，状态码 {response.status_code}：{response.text[:300]}"
    return response.json()["choices"][0]["message"]["content"]


def main():
    chunks = split_chunks(COURSE_PATH.read_text(encoding="utf-8"))
    api_key = load_api_key()
    print(f"资料已加载，共切成 {len(chunks)} 块。输入问题开始提问，输入 quit 退出。")
    print("试试：切块为什么要留重叠？ / 今天郑州天气怎么样？")
    while True:
        question = input("\n你问：").strip()
        if question.lower() in ("quit", "exit", "q"):
            print("再见。")
            break
        if not question:
            continue
        hits = retrieve(question, chunks)
        # 最高分太低说明资料里大概率没有，直接拒答，不浪费一次 API 调用
        if not hits or hits[0][0] < 2:
            print("资料中未提及（检索不到相关内容，直接拒答，不调用模型）。")
            continue
        print("检索命中：", "；".join(f"{c['title']}（得分 {s}）" for s, c in hits))
        print("助手：", ask_model(question, hits, api_key))


if __name__ == "__main__":
    main()
