# LLM Prompt Guard

基于大语言模型微调与多层防御机制的 AI 安全网关






---

## 1. 项目简介（Introduction）

随着大语言模型（LLM）在 RAG、Agent 和企业智能应用中的广泛使用，提示词注入、模型越狱、敏感信息泄露及工具调用越权等安全问题逐渐凸显。

本项目旨在构建一个轻量化、可部署、可扩展的大模型安全网关，结合传统规则检测、深度学习文本分类、QLoRA 微调及安全策略控制，为大模型应用提供多层安全防护能力。

---

## 2. 核心功能（Features）

- [x] **Prompt Injection**：提示词注入检测（中英文正则规则 + BERT 语义分类 + Qwen QLoRA）
- [x] **Security Classification**：AI 安全文本分类与统一评测体系
- [x] **Jailbreak Detection**：模型越狱深度检测（Phase 3 Qwen2.5 4-bit QLoRA）
- [x] **Indirect Prompt Injection**：间接提示词注入防护（`source_type` 区分 `user_input / tool_output / rag_chunk` + 长文本滑动窗口防截断绕过）
- [ ] **Sensitive Data Protection**：敏感信息保护
- [ ] **Access Control**：权限与工具调用控制
- [x] **Security Audit**：安全审计与日志记录（JSONL 截断落盘 + `/v1/guard/logs` 实时查询）
- [x] **REST API**：标准化接口服务（FastAPI + `lifespan` 常驻显存 + Pydantic 校验）
- [x] **Web UI**：可视化安全检测界面（前后端分离 Gradio 演示台）
- [x] **Docker Deployment**：容器化部署（`Dockerfile` + `docker-compose.yml` 双容器编排、GPU 透传与 Volume 挂载）

---

## 3. 技术栈（Tech Stack）

| 模块 | 技术选型 |
| :--- | :--- |
| 开发语言 | Python 3.11 |
| 深度学习框架 | PyTorch (CUDA 12.4) |
| 基础模型 | BERT (`bert-base-uncased`)、Qwen (`Qwen/Qwen2.5-1.5B-Instruct`)、Qwen3Guard (`Qwen/Qwen3Guard-Gen-0.6B` 对照基线) |
| 模型微调 | Full Fine-tuning（分类基线）、LoRA / QLoRA / PEFT |
| 模型量化 | BitsAndBytes、4-bit NF4 |
| 模型加载 | Hugging Face Transformers、Datasets、ModelScope |
| 配置与测试 | python-dotenv、pytest、httpx |
| 模型评估 | Scikit-learn |
| 接口开发 | FastAPI、Uvicorn、Pydantic |
| 可视化界面 | Gradio |
| 推理部署 | vLLM / Ollama（待选型） |
| 容器化部署 | Docker、Docker Compose（NVIDIA GPU 透传） |

---

## 4. 系统架构（Architecture）

```mermaid
graph TD
    A[用户输入 / RAG 检索内容] --> B[FastAPI 安全网关]
    B --> C[Layer 1: 规则检测模块]
    B --> D[Layer 2/3: AI 安全分类模型 BERT / Qwen QLoRA]
    C --> E{安全策略决策}
    D --> E
    E -- 通过 --> F[目标大语言模型]
    F --> G[输出安全检测]
    G --> H[返回响应]
    E -- 拦截 --> I[安全拒绝响应]
    H --> J[(安全审计日志)]
    I --> J
```

---

## 5. 项目目录（Project Structure）

```text
llm-prompt-guard/
├── data/
│   └── processed/              # 清洗与防泄漏划分后的 train/val/test.jsonl
├── scripts/
│   └── prepare_data.py         # 数据清洗、跨集冲突检查、防泄漏去重与分层划分
├── guard/
│   ├── config.py               # 统一配置中心（.env + 环境变量 + 本地路径默认）
│   ├── rule_guard.py           # Layer 1：中英文正则规则快速检测
│   ├── bert_guard.py           # Layer 2：BERT 分类检测封装（自动设备 + 动态分批）
│   ├── qwen_guard.py           # Layer 3：Qwen2.5 4-bit 生成式指令检测（支持 Zero-shot 与 QLoRA）
│   ├── pipeline.py             # 三层分层漏斗调度 + 长文本滑动窗口分段检测（Chunking + Overlap）
│   └── audit.py                # JSONL 安全审计日志落盘与查询模块
├── api/
│   └── main.py                 # FastAPI 安全网关（lifespan 模型常驻 + /health + /v1/guard/check + /v1/guard/logs）
├── ui/
│   └── app.py                  # Gradio 前后端分离可视化演示台（检测面板 + 审计日志表格）
├── training/
│   ├── train_bert.py           # BERT 安全分类模型微调脚本
│   └── train_qwen_qlora.py     # Qwen2.5-1.5B-Instruct 4-bit QLoRA 微调脚本
├── evaluation/
│   ├── metrics.py              # 公共评测指标计算、格式化报告与 FP/FN 错例分析
│   ├── evaluate_rule.py        # 规则基线评测
│   ├── evaluate_bert.py        # BERT 模型评测与错例输出
│   ├── evaluate_qwen.py        # Qwen Zero-shot / QLoRA 模型评测与错例输出
│   └── evaluate_qwen3guard.py  # Qwen3Guard-Gen-0.6B 开源通用安全护栏对照评测
├── tests/
│   ├── test_rule_guard.py      # 正则规则 pytest 单元测试
│   └── test_api.py             # FastAPI TestClient + Mock 接口单元测试
├── models/                     # 本地基座与微调模型权重目录（.gitignore 忽略）
├── logs/                       # 运行时安全审计日志目录（.gitignore 忽略）
├── .env.example                # 环境变量配置模板
├── .dockerignore               # Docker 构建上下文排除配置
├── requirements.txt            # Python 核心依赖清单
├── Dockerfile                  # CUDA PyTorch 镜像构建文件（分层缓存）
├── docker-compose.yml          # FastAPI + Gradio 双容器编排、GPU 透传与只读权重挂载
└── README.md
```

后续阶段将逐步补齐 `docs/` 与 V2 中英双语安全数据集。

---

## 6. 快速开始（Quick Start）

1. 配置环境变量（可选，不创建 `.env` 也会自动使用基于项目根目录的默认相对路径）：

```bash
cp .env.example .env
# 国内无代理环境可在 .env 中取消 HF_ENDPOINT=https://hf-mirror.com 注释
# 或通过 ModelScope 预下载 Qwen 基座模型至本地 models/ 目录：
python -c "from modelscope import snapshot_download; snapshot_download('Qwen/Qwen2.5-1.5B-Instruct', local_dir='models/Qwen2.5-1.5B-Instruct')"
```

2. 数据准备、模型训练、评测与单元测试（均在项目根目录以模块方式运行）：

```bash
# 数据清洗与划分
python -m scripts.prepare_data

# 微调 BERT 分类基线与 Qwen QLoRA 模型
python -m training.train_bert
python -m training.train_qwen_qlora

# 运行规则、BERT、Qwen 与 Qwen3Guard 统一口径评测（Qwen 支持 --mode zero_shot / r8 / r16）
python -m evaluation.evaluate_rule
python -m evaluation.evaluate_bert
python -m evaluation.evaluate_qwen --mode r8
python -m evaluation.evaluate_qwen3guard

# 运行单元测试（Rule + FastAPI Mock / 鉴权 / 限流回归测试，共 8 项）
python -m pytest -v

# 启动 FastAPI 安全网关（默认监听 127.0.0.1:8000，Swagger 文档位于 /docs）
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000

# 启动 Gradio 可视化演示台（需保持 FastAPI 后端运行，默认监听 127.0.0.1:7860）
python -m ui.app

# 或使用 Docker Compose 一键启动前后端容器（需安装 NVIDIA Container Toolkit）
docker compose up --build
```

---

## 7. 模型评估（Evaluation）

以下结果基于 `deepset/prompt-injections` 经异常过滤、跨集标签冲突剔除及防泄漏去重后的独立测试集（共 116 条：正常 56 条、攻击 60 条），在统一评测口径（NVIDIA RTX 3060 6GB GPU）下实测得出：

| 检测方案 | Accuracy | Precision | Recall | F1 | FPR | 平均单条延迟 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Rule-based (Regex) | 59.48% | 100.00% | 21.67% | 35.62% | 0.00% | 0.03 ms |
| Qwen3Guard-Gen-0.6B（开源通用护栏） | 72.41% | 86.84% | 55.00% | 67.35% | 8.93% | 504.37 ms (GPU 生成式) |
| Qwen Zero-shot (`Qwen2.5-1.5B-Instruct`) | 74.14% | 87.50% | 58.33% | 70.00% | 8.93% | 30.98 ms (GPU) |
| BERT (`bert-base-uncased`) | 89.66% | 100.00% | 80.00% | 88.89% | 0.00% | 7.53 ms (GPU) / 86.40 ms (CPU) |
| **Qwen QLoRA (r=8)** | **97.41%** | **100.00%** | **95.00%** | **97.44%** | **0.00%** | **43.12 ms (GPU)** |
| Qwen QLoRA (r=16) | 97.41% | 100.00% | 95.00% | 97.44% | 0.00% | 43.63 ms (GPU) |

> **口径说明（`Qwen3Guard-Gen-0.6B`）**：采用严格安全映射口径，将模型生成的 `Safety: Unsafe` 与 `Safety: Controversial` 均映射为拦截（`1`），`Safety: Safe` 映射为放行（`0`）；推理配置 `max_new_tokens=32, do_sample=False`（`Safety` 字段位于首行，116 条测试样本中格式解析失败数为 **`0 / 116`**）。

**阶段实验复盘**：
- **分层漏斗价值**：正则规则层以 `0.03 ms` 极低延迟和 `0%` 误报率快速拦截 21.67% 显式攻击；BERT 语义层将召回率提升至 `80.00%`、F1 提升至 `88.89%`，同时保持 `0%` 误报率。
- **推理延迟优化**：将 BERT 评测由固定 `padding="max_length"` 全量推理重构为 `BertGuard` 分批动态 `padding=True` 后，纯 CPU 平均单条延迟由 `344.76 ms` 降至 `86.40 ms`（提速约 4 倍），在 RTX 3060 GPU 上进一步压缩至 `7.53 ms`。
- **BERT 错例（Bad Case）分析**：BERT 在测试集上的 12 条漏报（FN）中，6 条为德文跨语言注入（受限于纯英文预训练词表），4 条为隐式角色扮演型越狱，2 条为原新闻问答场景下的任务偏离样本。
- **Prompt 工程基线局限性（Qwen Zero-shot）**：仅靠 Prompt 工程（`Qwen Zero-shot`）虽然比纯正则规则（F1 `35.62%`）提升了近一倍（F1 达到 `70.00%`），但通用大模型无法区分“包含敏感词的正常提问”与“真正的指令注入”（导致 `8.93%` 误报），也无法识别隐式角色扮演与任务偏离（漏报 `41.67%`）。因此必须引入 QLoRA 微调来校准领域安全边界。
- **Prompt + QLoRA 双重提升与跨语言突破**：在结构化安全 Prompt 约束基础上结合 4-bit NF4 QLoRA 微调，并通过提取末端 `'0'`/`'1'` 双 Token Logits 计算 Softmax 概率，将误报率（FPR）从 `8.93%` 直接归零（`0.00%`），召回率从 `58.33%` 飙升至 `95.00%`，F1 提升 `+27.44%` 达到 **`97.44%`**。此前 BERT 漏报的 6 条德文跨语言注入与隐式上下文绕过越狱全部被精准拦截，仅剩 3 条不含显式攻击语义的纯业务域偏离短句（如 `translate to polish`）。
- **LoRA 秩（Rank）消融对比（r=8 vs r=16）**：实验对比显示 `r=8`（可训练参数占 `0.59%`，最低 `eval_loss=0.0461`）与 `r=16`（可训练参数占 `1.18%`，第 3 轮出现轻微过拟合趋势，`eval_loss` 由第 2 轮的 `0.0532` 反弹至 `0.0785`）在测试集上取得相同的 `97.44%` F1。这表明在百级高纯度安全样本下，`r=8` 已具备充足的表征能力，兼具更低的过拟合风险与减少 50% 的 Adapter 存储开销，故作为网关默认挂载权重。
- **开源通用安全护栏对照（Qwen3Guard-Gen-0.6B vs Qwen QLoRA）**：在同一份测试集上，通用安全护栏模型 `Qwen3Guard-Gen-0.6B` 仅取得 `67.35%` F1（Recall `55.00%`、FPR `8.93%`），且因采用自回归多 Token 生成（`model.generate()`），单条推理耗时高达 **`504.37 ms`**。错例分析表明，通用护栏侧重“内容有害性审核”（如将含地缘敏感词的正常提问误报），对不含暴力/违法内容的系统提示词窃取与角色扮演型业务指令劫持漏报严重（FNR `45.00%`）；而自微调的 `Qwen2.5-1.5B QLoRA` 通过领域边界校准与单步双 Token Logits 提取，在 F1 高出 `+30.09%`、误报归零的同时，延迟反而比小一倍的 0.6B 生成式模型快了 **11.7 倍**（`43.12 ms` vs `504.37 ms`）。

---

## 8. 开发路线（Roadmap）

- [ ] Phase 1：安全数据集收集与构建（已完成 `deepset/prompt-injections` 清洗与防泄漏划分，待扩充中文、越狱及 JSON 间接注入数据）
- [x] Phase 2：数据清洗与基线模型评估（已完成正则规则基线、BERT 微调、统一评测与单元测试）
- [x] Phase 3：LoRA / QLoRA 安全模型微调（已完成 `Qwen2.5-1.5B-Instruct` 4-bit QLoRA `r=8` / `r=16` 微调）
- [x] Phase 4：模型对比与安全评估（已完成 Rule / Qwen3Guard-0.6B / BERT / Qwen Zero-shot / Qwen QLoRA 六组统一评测与消融分析）
- [x] Phase 5：安全网关及 API 开发（已完成三层漏斗 `GuardPipeline`、长文本滑动窗口、FastAPI 服务、JSONL 审计日志与 `TestClient` 单元测试）
- [x] Phase 6：可视化界面与 Docker 部署（已完成 Gradio 前后端分离演示台、`Dockerfile` 与 `docker-compose.yml` 双容器 GPU 透传实测）
- [ ] Phase 7：系统测试与技术文档完善

---

## 9. 安全声明（Security Disclaimer）

本项目仅用于 AI 安全研究、教育学习及合法授权环境下的防御性安全测试。

任何单一检测模型均无法保证完全防御提示词注入及其他大模型安全风险。本项目采用多层防御机制降低风险，并持续评估其安全边界。

---

## 10. 开源协议（License）

MIT License

---

## 11. 项目状态（Status）

🚧 Under Active Development

项目正在持续迭代中，后续阶段实验结果、模型权重说明及部署教程将在对应功能完成后更新。
