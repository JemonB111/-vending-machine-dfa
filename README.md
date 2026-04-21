# 有穷自动机（DFA）· 自动售卖机模拟器

> 编译原理大作业 · 在线演示：https://superb-licorice-a60865.netlify.app/
> 纯前端实现，双击 `index.html` 即可本地运行，无需任何配置

---

## 🚀 如何运行

### 方式一：在线访问（推荐，零配置）
直接打开链接：**https://superb-licorice-a60865.netlify.app/**
任何设备、任何浏览器都能用，不需要装任何东西。

### 方式二：本地运行
双击 `index.html`，用浏览器打开即可。

### 方式三：运行 Python 版本（查看代码逻辑）
```bash
python dfa_engine.py
```
会输出完整的 DFA 形式化定义、状态转移表和模拟投币过程。

---

## 📁 项目文件结构

```
vending-machine-dfa/
├── index.html          ← 网页主文件（前端可视化，双击运行）
├── dfa_engine.py       ← Python DFA 核心引擎（算法实现，可独立运行）
└── README.md           ← 本文档
```

| 文件 | 作用 | 用途 |
|------|------|------|
| `index.html` | 前端可视化界面，包含 JS 版 DFA 逻辑 | 在线演示、展示 |
| `dfa_engine.py` | Python 版 DFA 引擎，带详细注释 | 代码展示、学习理解 |

> 两个文件的 DFA 逻辑完全一致，`dfa_engine.py` 是**算法核心代码**，`index.html` 是**同逻辑的前端可视化版本**。

---

## 🎮 使用流程

1. **选商品**：点击左侧货架（可乐/矿泉水/咖啡等），每件商品价格不同
2. **投币**：点击「0.5 元」或「1 元」按钮
3. **观察右侧**：DFA 状态图**实时高亮**当前状态，状态转换历史同步追加
4. **出货**：累计金额 ≥ 商品价格时自动出货，并计算找零
5. **重置**：点击「取消 / 重新开始」随时重置

---

## 📐 DFA 形式化定义

### 确定性有穷自动机（DFA）

DFA 是编译原理的核心模型，定义为五元组：

```
M = (Q, Σ, δ, q₀, F)
```

| 符号 | 含义 | 本项目对应 |
|------|------|-----------|
| Q  | 状态集合 | S0~Sn（按已投金额分档） |
| Σ  | 输入字母表 | { 0.5元, 1元 } |
| δ  | 转移函数 δ(状态, 输入)→新状态 | 金额累加 + 钳制 |
| q₀ | 初始状态 | S0（投了 0 元） |
| F  | 接受状态集合 | { Sn }（投够钱，出货） |

### 状态定义（以可乐 3元为例）

```
S0 = 已投 0 元（初始状态）
S1 = 已投 0.5 元
S2 = 已投 1 元
S3 = 已投 1.5 元
S4 = 已投 2 元
S5 = 已投 2.5 元
S6 = 已投 ≥ 3 元  ← 接受状态，触发出货
```

状态转移表（δ 函数）：

| 当前状态 | 含义   | 投 0.5元 | 投 1元 |
|---------|--------|---------|-------|
| S0 | 0 元   | S1 | S2 |
| S1 | 0.5 元 | S2 | S3 |
| S2 | 1 元   | S3 | S4 |
| S3 | 1.5 元 | S4 | S5 |
| S4 | 2 元   | S5 | S6 |
| S5 | 2.5 元 | S6 | S6 |
| S6 | ≥3 元  | S6 | S6 |

### Python 版运行示例

```bash
$ python dfa_engine.py

════════════════════【示例1】购买可乐（¥3.0）════════════════════

=======================================================
  DFA 形式化定义 M = (Q, Σ, δ, q₀, F)
=======================================================
  商品：可乐  价格：¥3.0
  ───────────────────────────────────────
  Q  = { S0, S1, ..., S6 }  （共 7 个状态）
  Σ  = { 0.5元, 1元 }  （输入字母表）
  q₀ = S0  （初始状态，已投 ¥0.0）
  F  = { S6 }  （接受状态，已投 ≥ ¥3.0，出货）
  δ  = 转移函数（见转移表）
=======================================================

  投入 1元 → δ(S0, 1元) → S2  |  已投 ¥1.0，还需 ¥2.0
  投入 1元 → δ(S2, 1元) → S4  |  已投 ¥2.0，还需 ¥1.0
  投入 1元 → δ(S4, 1元) → S6  |  已投 ¥3.0，出货！找零 ¥0.0
```

---

## 💻 Python 核心代码（dfa_engine.py）

### 1. DFA 引擎类结构

```python
class VendingMachineDFA:
    """自动售卖机 DFA 引擎"""

    def __init__(self, product_name, price_fen):
        self.product_name = product_name    # 商品名称
        self.price_fen = price_fen          # 商品价格（分）
        self.inserted_fen = 0               # 已投金额（分）
        self.history = []                   # 状态转移历史
```

### 2. 状态表示：用"分"（整数）避免浮点精度问题

```python
def to_state_id(self, amount_fen):
    """
    将累计金额映射到状态编号
    每 50分（0.5元）对应一个状态，超出则钳制到接受状态

    例：price=300分（3元）
        0分   → S0   （初始）
        100分 → S2   （投了1元）
        300分 → S6   （接受状态，出货）
    """
    return min(amount_fen // 50, self.max_state_id)
```

> **为什么用"分"不用"元"？**  
> 0.1 + 0.2 用浮点数算得 0.30000000000000004，但用整数 10 + 20 = 30 完全精确。

### 3. 转移函数 δ 的实现

```python
def insert_coin(self, coin_fen):
    """投入硬币，触发 DFA 状态转移"""
    # 记录转移前的状态
    prev_state_id = self.to_state_id(self.inserted_fen)

    # ── 核心：执行状态转移 δ(current, coin) → next ──
    self.inserted_fen += coin_fen
    self.inserted_fen = min(self.inserted_fen, self.price_fen + 100)

    # 计算转移后的状态
    new_state_id = self.to_state_id(self.inserted_fen)
    is_accept = self.inserted_fen >= self.price_fen

    if is_accept:
        # 进入接受状态 → 出货 + 找零
        ...
```

> 转移函数本质是查二维表 δ(Sᵢ, coin)→Sⱼ。本题状态有等差规律，  
> 用加法实现效果完全等价，时间复杂度 O(1)。

---

## 🎨 前端核心代码（index.html 内嵌 JS）

### SVG 状态图动态绘制

```javascript
// 不同商品价格 → 状态数量不同 → 动态生成节点
function getNodes(price) {
  const stateCount = price / 5;  // 状态数 = 价格 / 5角
  for (let i = 0; i <= stateCount; i++) {
    nodes.push({
      x: marginX + i * spacing,
      y: i % 2 === 0 ? 170 : 85,  // 之字形排列
      isAccept: (i === stateCount), // 最后一个是接受状态（双圈）
    });
  }
}

// 当前激活状态加辉光特效
circle.setAttribute('filter', 'url(#glow)');
```

### 投币交互 → DFA 状态转移

```javascript
function insertCoin(coinFen) {
  const prevState = toStateId(inserted, selProduct.price);
  inserted = Math.min(inserted + coinFen, selProduct.price + 10);
  const newState  = toStateId(inserted, selProduct.price);
  // 更新状态图高亮、追加转换历史、检查是否出货...
}
```

---

## 🧠 设计亮点

| 问题 | 解决方案 |
|------|---------|
| 浮点精度 | 全程使用"分"（整数）计算，输出时除以100转换为"元" |
| 不同商品不同价格 | 状态数 = 价格/50分，动态生成，不硬编码 |
| 转移函数实现 | 利用等差规律用加法代替二维查表，O(1) |
| 可视化 | 纯 SVG + JavaScript 手绘状态图，无依赖第三方库 |
| 零配置运行 | 所有代码内嵌单 HTML 文件，无需服务器 |
| 在线访问 | 通过 Netlify 部署，发链接就能用 |

---

## 📊 多商品支持

选不同商品时，DFA 的规模会自动调整：

| 商品   | 价格  | 状态数量 | 接受状态 | 状态图 |
|--------|-------|---------|---------|--------|
| 绿茶   | 1.5元 | 4 个    | S3 | 较短 |
| 矿泉水 | 2.0元 | 5 个    | S4 | 中等 |
| 可乐   | 3.0元 | 7 个    | S6 | 标准 |
| 咖啡   | 5.0元 | 11 个   | S10 | 较长 |

切换商品时，右侧状态图、转移表、形式化定义**全部自动更新**。

---

## 🔧 技术栈

- **算法**: Python 3（DFA 核心引擎）
- **前端**: 原生 HTML + CSS + JavaScript（无框架依赖）
- **可视化**: SVG 手绘状态转移图
- **部署**: Netlify（免费静态托管）
