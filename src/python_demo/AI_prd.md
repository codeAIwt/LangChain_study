# AI_prd 食谱推荐指南_私厨管家

## 功能描述
AI私厨管家是一个基于LangChain和多模态大语言模型的食谱推荐系统。用户可以通过输入食材、口味、需求等条件或者拍摄自家冰箱或厨房的食物照片，系统会自动识别并推荐符合要求的食谱。

---

## 模型配置

### 多模态模型：Qwen2-VL-2B-Instruct

本项目使用 **Qwen2-VL-2B-Instruct** 作为多模态大语言模型，支持图像理解和文本生成。

#### 模型信息

| 属性 | 说明 |
|------|------|
| **模型名称** | Qwen2-VL-2B-Instruct |
| **模型路径** | `/home/tsuki/workspace/LangChain_study/models/Qwen2-VL-2B/` |
| **模型大小** | 约 4.2GB |
| **参数量** | 2B |
| **上下文长度** | 32K tokens |
| **支持模态** | 文本 + 图像 |

#### 模型文件结构

```
models/Qwen2-VL-2B/
├── config.json                    # 模型配置
├── generation_config.json         # 生成配置
├── model-00001-of-00002.safetensors  # 模型权重（3.8GB）
├── model-00002-of-00002.safetensors  # 模型权重（410MB）
├── preprocessor_config.json       # 预处理器配置
├── tokenizer.json                 # 分词器
├── tokenizer_config.json          # 分词器配置
├── vocab.json                     # 词汇表
└── merges.txt                     # BPE 合并规则
```

#### 安装依赖

```bash
# 安装 transformers 和 torch
uv pip install transformers torch torchvision qwen-vl-utils
```

#### 性能优化建议

| 优化方式 | 配置 | 效果 |
|---------|------|------|
| **量化** | `torch_dtype=torch.float16` | 减少显存占用 50% |
| **GPU 加速** | `device_map="auto"` | 自动分配到 GPU |
| **批处理** | 多张图片同时处理 | 提高吞吐量 |
| **减小分辨率** | 降低输入图片尺寸 | 加速推理 |

#### 模型对比

| 模型 | 大小 | 多模态 | 速度 | 适用场景 |
|------|------|--------|------|----------|
| **Qwen2-VL-2B** | 4.2GB | ✅ | 快 | 开发/测试 |
| **Qwen2-VL-7B** | 16GB | ✅ | 中等 | 生产环境 |
| **Qwen2-VL-72B** | 144GB | ✅ | 慢 | 高精度要求 |
| **Qwen2.5-Coder-3B** | 2.3GB | ❌ | 快 | 纯文本代码 |

---

## 功能模块
- 对话交互模块: 用户可以通过文字\图片\语音与系统进行交互，输入食材、口味、需求等条件。
- 图像识别模块: 系统可以通过识别用户上传的食物照片，自动提取食材信息。
- 智能搜索模块: 系统可以根据用户输入的食材、口味、需求等条件，智能联网搜索互联网中的食谱。
- 智能排序模块: 系统可以根据用户输入的条件,健康价值, 智能排序推荐的食谱。
- 创意建议模块: 当找不到符合要求的食谱时，系统可以根据用户的输入，智能建议一些可能的食谱。

## 系统架构
1. 前后端分离
   - 前端: 基于Vue3 实现用户交互界面。
   - 后端: 基于Flask + SQLAlchemy + python 实现业务逻辑和数据库操作。
2. 数据库: 基于PostgreSQL(Docker Compose) 实现用户信息、食谱信息、健康价值等。
3. 接口: 基于FastAPI 实现与前端的接口通信。
