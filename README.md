# ai-dev

wang 的 AI 应用开发学习仓库。主线项目：AI 课程知识库与学习答疑助手（RAG）。

## 当前进度

- Python 基础语法练习（`day1.py`）
- 第一次大模型 API 调用：阿里云百炼 qwen-plus（`test_api.py`，2026-12-23 跑通）
- 多轮对话：维护 messages 上下文（`chat.py`，2026-12-23 跑通）
- 最小 RAG（`rag.py` + `data/course.md`，2026-12-25 跑通）：20 节课程资料按标题切块，中文双字组合关键词检索 top3，拼 prompt 让 qwen-plus 带出处编号回答；检索分过低时直接拒答「资料中未提及」，不调用模型、不编造

## 运行方式

1. 激活虚拟环境：`.\.venv\Scripts\Activate.ps1`
2. 在项目根目录建 `.env` 文件，写入一行 `DASHSCOPE_API_KEY=你的Key`（Key 只放 .env，不进代码、不进仓库）
3. 安装依赖：`pip install requests`
4. 运行 RAG 问答：`python rag.py`，输入问题提问，输入 `quit` 退出

试一试：问「切块为什么要留重叠？」看检索命中与出处编号；问「今天郑州天气怎么样？」看资料外拒答。

## 下一步

- embedding 向量检索 + SQLite 存文档块，与关键词检索做对比
- FastAPI 接口（POST /ask）+ Streamlit 演示界面
- 20 题测试集评测：检索命中率、回答正确率，结果写回本 README
