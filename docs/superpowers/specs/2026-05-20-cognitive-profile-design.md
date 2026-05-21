# 动态认知画像系统 — 设计规格

日期：2026-05-20  
角色：教育AI系统架构师 + 学习科学研究员 + AI产品设计专家

---

## 一、整体画像系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    前端可视化层                          │
│  认知仪表盘 │ 知识断层图 │ 成长曲线 │ 学习人格卡片       │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                 教学策略引擎                            │
│  策略选择 │ 难度调节 │ 语气适配 │ 激励策略              │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              动态认知画像 (CognitiveProfile)             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │认知能力  │ │知识拓扑  │ │学习人格  │ │成长轨迹  │  │
│  │维度      │ │断层分析  │ │画像      │ │时间序列  │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              LLM 认知分析层                             │
│  对话深度分析 │ 错误模式识别 │ 元认知探测 │ 策略建议    │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              行为数据采集层 (LearningRecord+)            │
│  答题记录 │ 对话交互 │ 时间分布 │ 修正行为 │ 提问模式  │
└─────────────────────────────────────────────────────────┘
```

三层升级：
- 数据采集层：从简单记录升级为多维行为日志
- 认知分析层：新增LLM驱动的深度分析
- 策略引擎层：新增教学策略联动

---

## 二、数据流设计

```
用户发言
  │
  ├─→ [Router] 统一语气路由（非二选一，而是统一温暖基调 + 内容方向选择）
  │     ├─ 闲聊方向 → 友好回应，不推知识
  │     └─ 学习方向 → 友好回应，自然切入知识
  │
  ├─→ [Cognitive Analyzer] LLM 深度分析本轮对话
  │     ├─ 输出：认知状态变化 δ
  │     ├─ 输出：知识断层发现
  │     ├─ 输出：学习行为特征
  │     └─ 输出：教学策略建议
  │
  ├─→ [Profile Updater] 增量更新认知画像
  │     ├─ 更新认知维度得分
  │     ├─ 更新知识拓扑
  │     ├─ 更新学习人格指标
  │     └─ 追加成长轨迹节点
  │
  └─→ [Strategy Engine] 选择教学策略
        ├─ 调节下轮讲解深度
        ├─ 调节题目难度
        ├─ 选择激励方式
        └─ 反馈给 Agent
```

---

## 三、数据库存储结构

### 3.1 核心表：cognitive_profile

```sql
CREATE TABLE cognitive_profile (
    user_id TEXT PRIMARY KEY,
    data TEXT NOT NULL,  -- JSON: CognitiveProfile
    updated_at TEXT NOT NULL
);
```

### 3.2 CognitiveProfile 数据结构

```python
class CognitiveProfile:
    user_id: str
    
    # === 认知能力维度 (0.0~1.0) ===
    cognition: CognitionDimensions  # 理解/推理/迁移/记忆/关联/元认知/注意力
    
    # === 知识拓扑 ===
    knowledge_topology: KnowledgeTopology  # 知识树 + 断层 + 依赖
    
    # === 学习人格 ===
    learning_persona: LearningPersona  # 类型 + 各维度得分
    
    # === 成长轨迹 ===
    growth_trajectory: list[GrowthSnapshot]  # 时间序列快照
    
    # === 当前教学策略 ===
    active_strategy: TeachingStrategy
```

### 3.3 认知维度

```python
class CognitionDimensions:
    comprehension: float      # 理解能力 — 概念解释的准确度、用自己的话复述的能力
    reasoning: float          # 推理能力 — 从已知推导未知的能力
    transfer: float           # 迁移能力 — 将知识应用到新场景的能力
    memory_retention: float   # 长期记忆 — 间隔后回忆的能力
    knowledge_linking: float  # 知识关联 — 跨知识点连接的能力
    autonomy: float           # 自主学习 — 主动探索、提问深度的能力
    metacognition: float      # 元认知 — 对自己知道/不知道的意识
    attention_stability: float # 注意力 — 学习时段的稳定性

# 推断方式（每条附证据）：
# - comprehension: LLM分析学生对概念的解释是否准确，是否出现"表面理解"
# - reasoning: 学生能否从A知识点推导B知识点，回答"为什么"的质量
# - transfer: 学生能否用学过的知识解决新问题，类比能力
# - memory_retention: 间隔重复提问同一知识点，正确率变化
# - knowledge_linking: 学生主动关联不同知识点的频率和质量
# - autonomy: 学生主动提问的深度、是否自己探索
# - metacognition: 学生说"我不太理解这个"、"这个我会"与实际的匹配度
# - attention_stability: 学习时段的规律性、单次学习时长稳定性
```

### 3.4 知识拓扑

```python
class KnowledgeTopology:
    knowledge_tree: dict[str, KnowledgeNode]  # topic → node
    gap_analysis: list[KnowledgeGap]          # 发现的断层
    dependency_graph: dict[str, list[str]]    # topic → prerequisites

class KnowledgeNode:
    topic: str
    mastery_level: float          # 0.0~1.0 掌握度
    confidence: float             # 系统对该评估的置信度
    last_tested_at: str
    error_patterns: list[str]     # 典型错误模式
    misconception_flags: list[str] # 检测到的误解
    prerequisite_gaps: list[str]  # 缺失的前置知识

class KnowledgeGap:
    topic: str                    # 断裂位置
    missing_prerequisite: str     # 缺失的前置知识
    evidence: str                 # 诊断证据
    detected_at: str
    severity: float               # 严重程度 0.0~1.0
```

### 3.5 学习人格

```python
class LearningPersona:
    primary_type: str             # 主导类型
    type_scores: dict[str, float] # 各类型得分 (0~1)
    # 类型：
    # - "探索型": 喜欢广度、主动关联、发散思维
    # - "冲刺型": 高强度集中、目标驱动、考前爆发
    # - "机械型": 重复刷题、缺少理解、模板化
    # - "拖延型": 学习间隔长、最后期限驱动
    # - "焦虑型": 频繁自我怀疑、过度关注正确率
    # - "自主型": 独立规划、善于提问、元认知强
    # - "波动型": 学习状态不稳定、兴趣驱动
    
    behavioral_indicators: dict[str, float]  # 行为指标原始值
    trend: str                               # 变化趋势
```

### 3.6 成长轨迹

```python
class GrowthSnapshot:
    timestamp: str
    cognition_snapshot: dict[str, float]  # 各维度当时的值
    mastery_snapshot: dict[str, float]    # 各知识点当时的掌握度
    milestone: str | None                 # 里程碑事件
    bottleneck: str | None                # 当前瓶颈
```

### 3.7 增强学习记录

扩展现有 `learning_records` 表，增加字段：

```sql
ALTER TABLE learning_records ADD COLUMN cognitive_analysis TEXT;
-- JSON: {cognition_delta, gap_found, persona_indicators, strategy_suggestion}
```

---

## 四、画像更新机制

### 4.1 更新触发时机

| 触发事件 | 更新内容 |
|---------|---------|
| 每次对话结束 | 认知维度微量调整 + 知识拓扑更新 |
| 答题后 | 掌握度更新 + 错误模式分析 |
| 每5次交互 | 学习人格指标重算 |
| 每日/周 | 成长轨迹快照 + 艾宾浩斯检查点 |
| 学生自我评估 | 元认知校准（对比自评 vs 实际） |

### 4.2 LLM分析Prompt设计

```text
你是一个教育认知诊断专家。分析以下学生交互，输出JSON：

学生消息：{message}
AI回复：{answer}
学生下一轮回复：{next_message}
当前认知画像：{current_profile}

请分析并输出JSON：
{
  "cognition_delta": {
    "comprehension": 0.02,     // +提高 -下降 0不变
    "reasoning": 0.0,
    ...
  },
  "knowledge_update": {
    "topic": "二叉树遍历",
    "mastery_change": 0.05,
    "error_pattern": null,     // 或 "混淆前序和中序"
    "misconception": null,     // 或 "认为遍历必须用递归"
    "prerequisite_gap": null   // 或 "递归概念"
  },
  "persona_indicators": {
    "exploration_score": 0.3,  // 探索倾向
    "anxiety_score": 0.1,      // 焦虑迹象
    "autonomy_score": 0.5      // 自主性
  },
  "bloom_level": "understanding",  // 布鲁姆层级
  "strategy_suggestion": "当前处于理解层，建议增加应用层练习"
}
```

### 4.3 艾宾浩斯遗忘检查

```python
# 在知识点首次记录后，按遗忘曲线节点安排虚拟检查：
# 20分钟后 → 1小时后 → 1天后 → 3天后 → 7天后 → 30天后
# 如果学生在检查点附近主动提问该知识点 → 正确 = 强记忆
# 如果学生在检查点附近答错 → 标记为遗忘风险
# 如果学生从未回顾 → 30天后标记为可能遗忘
```

---

## 五、统一语气 + 教学策略引擎

### 5.1 语气统一方案

**核心理念：** 不分"闲聊模式"和"学习模式"，而是统一用温暖亲切的语气，根据内容方向自然切换话题深度。

```
系统消息（所有对话共用）：
"你是 EduForge AI 学习伙伴，一个温暖、专业、善于倾听的导师。
 像一位耐心的学长/学姐一样与学生交流。
 - 日常对话：自然回应，像朋友聊天
 - 学习问题：用亲切的方式引导思考，先理解学生的困惑再讲解
 - 讲解风格：从学生的生活经验出发建立联系，避免生硬灌输
 - 永远不要用'你应该'、'你必须'这样的命令式表达
 - 鼓励学生自己发现答案，而不是直接给答案"
```

路由不再是二选一，而是**方向选择**：闲聊方向 vs 学习方向，但语气一致。

### 5.2 教学策略引擎

```python
class StrategyEngine:
    def select_strategy(self, profile: CognitiveProfile, intent: str, context: dict) -> TeachingStrategy:
        """
        根据认知画像 + 当前意图 + 对话上下文选择最优教学策略
        """
        strategies = {
            "scaffold": "支架式",     # 最近发展区：给足支持，逐步撤离
            "socratic": "苏格拉底式", # 不直接回答，用问题引导
            "analogy": "类比式",      # 用生活经验建立联系
            "challenge": "挑战式",    # 给略超能力的问题
            "review": "回顾式",       # 激活前置知识
            "practice": "练习式",     # 针对性练习
            "explore": "探索式",      # 开放性问题，自主发现
            "support": "支持式",      # 降低难度，重建信心
        }
        
        # 规则示例：
        if profile.cognition.comprehension < 0.3:
            return strategies["scaffold"]  # 理解弱 → 多支持
        if profile.learning_persona.primary_type == "探索型":
            return strategies["explore"]   # 探索型 → 开放引导
        if profile.cognition.metacognition > 0.6:
            return strategies["socratic"]  # 元认知强 → 苏格拉底
        if profile.learning_persona.primary_type == "焦虑型":
            return strategies["support"]   # 焦虑 → 降低压力
        ...
```

### 5.3 Agent协同

每种策略对应不同的 Prompt 模板：

```
strategy: "socratic"
prompt: "不要直接告诉学生答案。先问'你觉得可能是什么原因？'，引导学生自己推理。"

strategy: "analogy"
prompt: "找一个学生熟悉的生活场景来类比这个概念。比如栈就像叠盘子..."

strategy: "scaffold"
prompt: "把这个概念拆成3个小步骤。每讲一步，确认学生理解后再继续。"
```

---

## 六、教育理论落地

### 6.1 布鲁姆认知分类

| 层级 | 行为指标 | 系统检测方式 |
|------|---------|------------|
| 记忆 | 能复述定义 | 直接提问"X是什么" |
| 理解 | 能用自己的话解释 | LLM分析解释的准确性和原创性 |
| 应用 | 能用知识解决问题 | 给新场景题目，检测能否解决 |
| 分析 | 能拆解复杂问题 | 检测学生是否主动分解问题 |
| 评价 | 能比较不同方案 | 检测学生是否讨论优劣 |
| 创造 | 能提出新解法 | 检测学生是否提出原创方案 |

系统通过分析学生对问题的回应深度，自动定位当前布鲁姆层级，并引导上升。

### 6.2 艾宾浩斯遗忘曲线

- 每个知识点记录首次掌握时间
- 按曲线节点（20min, 1h, 1d, 3d, 7d, 30d）安排虚拟检查
- 学生在检查点附近的相关提问自动计为一次复习
- 遗忘风险 = 是否在检查窗口内主动回顾

### 6.3 最近发展区 (ZPD)

```
当前水平 (可独立完成) ──→ ZPD (需要帮助才能完成) ──→ 超出能力 (即使帮助也无法完成)
```

系统通过检测：
- 学生独立回答正确 → 在ZPD之下
- 学生在提示后正确 → 在ZPD内 → 最佳教学区
- 学生在提示后仍错误 → 在ZPD之上 → 需要降低难度或补充前置知识

策略：始终在ZPD内出题和教学。

### 6.4 掌握学习理论

- 每个知识点有 `mastery_level` (0.0~1.0)
- mastery < 0.7 → 不能进入依赖该知识的下一个知识点
- 自动检测 `prerequisite_gaps` → 先补前置再前进
- 周期性回顾 → mastery 衰减模型

### 6.5 元认知理论

- 每N轮对话，系统问一个元认知问题："你觉得刚才这个概念你掌握得怎么样？"
- 对比学生自评 vs 系统评估 → 元认知校准
- 元认知偏差大 → 标记为"伪掌握"风险

---

## 七、前端可视化方案

### 7.1 认知仪表盘（替换当前洞察面板）

```
┌─ 认知仪表盘 ────────────────────────┐
│ 布鲁姆层级: ████░░ 理解 → 应用      │
│                                     │
│ 理解 ████████░░ 0.72  ↑           │
│ 推理 ██████░░░░ 0.45  →           │
│ 迁移 ████░░░░░░ 0.38  ↑           │
│ 记忆 ████████░░ 0.81  ↓           │
│ 关联 █████░░░░░ 0.52  →           │
│ 元认知 ███░░░░░░ 0.31  ↑          │
│ 注意 ███████░░░ 0.67  →           │
│                                     │
│ 学习人格: 探索型 · 自主型           │
│ 当前策略: 苏格拉底式引导             │
└─────────────────────────────────────┘
```

### 7.2 知识断层图

```
二叉树
├── 二叉树遍历 ✅ 0.85
│   ├── 前序遍历 ✅ 0.90
│   ├── 中序遍历 ⚠️ 0.45  ← 断层！
│   │   └── 前置缺失: 递归理解
│   └── 后序遍历 ✅ 0.78
├── 二叉搜索树 🔴 0.20  ← 严重断层
│   └── 前置缺失: 中序遍历, 比较逻辑
└── 平衡树 ⬜ 未学习
```

### 7.3 成长曲线

```
掌握度
1.0 ┤          ╭─ 栈
0.8 ┤    ╭────╯
0.6 ┤   ╱
0.4 ┤  ╱ ╲
0.2 ┤ ╱   ╰── 递归
0.0 ┼──────────────→ 时间
     D1  D3  D7  D14
```

---

## 八、核心创新点

1. **认知维度量化** — 不是标签，是基于LLM行为分析的8维认知能力数值
2. **知识断层自动发现** — 不是错误率统计，是通过错误传播链定位"真正的断裂点"
3. **布鲁姆层级追踪** — 实时定位学生在哪个认知层级，引导上升
4. **伪掌握检测** — 对比自评 vs 实际表现，发现"以为自己会了"
5. **艾宾浩斯遗忘管理** — 主动检查、被动监测双轨
6. **ZPD驱动教学** — 始终在最近发展区内出题
7. **学习人格画像** — 行为数据驱动的学习风格识别，非娱乐化标签
8. **统一温暖语气** — 不分闲聊/学习，始终亲切自然

---

## 九、与传统画像系统的区别

| 维度 | 传统系统 | 本系统 |
|------|---------|--------|
| 数据来源 | 显式标签、点击 | 对话深度分析、行为推断 |
| 画像类型 | 兴趣偏好、人口统计 | 认知状态、知识拓扑 |
| 更新方式 | 规则匹配 | LLM认知分析 + 规则 |
| 教学联动 | 无 | 策略引擎实时驱动 |
| 理论支撑 | 无 | 布鲁姆+遗忘曲线+ZPD+掌握学习+元认知 |
| 可视化 | 标签云 | 认知仪表盘+断层图+成长曲线 |
| 核心价值 | 用户画像 | 教育诊断 |
