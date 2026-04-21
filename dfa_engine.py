"""
dfa_engine.py — DFA（有穷自动机）核心引擎
用于实现自动售卖机的状态机逻辑

编译原理大作业：有穷自动机的应用 —— 自动售卖机模拟器

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

核心思想：
    将"投币购买商品"的过程建模为一个确定性有穷自动机（DFA）
    
    DFA 形式化定义 M = (Q, Σ, δ, q₀, F)：
    - Q：状态集合（S0, S1, ..., Sn），每个状态代表一个累计投币金额
    - Σ：输入字母表 = {0.5元, 1元}（两种硬币面额）
    - δ：转移函数 δ(Sᵢ, coin) → Sⱼ（查表，O(1)）
    - q₀：初始状态 S0（已投 0 元）
    - F：接受状态集 {Sn}（已投金额 ≥ 商品价格，触发出货）

设计细节：
    使用"分"为最小单位（整数运算），避免浮点数 0.1+0.2≠0.3 的精度问题
    例如：1.5元 = 150分，3元 = 300分
    
    硬币面额：0.5元 = 50分，1元 = 100分
    
    商品价格不同 → DFA 状态数不同：
    - 1.5元商品（150分）：S0~S3（4个状态）
    - 3元商品（300分）：  S0~S6（7个状态）
    - 5元商品（500分）：  S0~S10（11个状态）
"""

from typing import Optional


class VendingMachineDFA:
    """自动售卖机 DFA 引擎"""

    def __init__(self, product_name: str = "", price_fen: int = 300):
        """
        初始化 DFA
        
        Args:
            product_name: 商品名称
            price_fen:    商品价格（单位：分），如 3元 = 300分
        """
        self.product_name = product_name
        self.price_fen = price_fen        # 商品价格（分）
        self.inserted_fen = 0             # 已投金额（分）
        self.history = []                 # 状态转移历史记录

    # ──────────────────────────────────────────────
    #  DFA 五元组之 δ：转移函数
    # ──────────────────────────────────────────────

    @property
    def max_state_id(self) -> int:
        """最大状态编号 = price_fen // 50（每0.5元一个状态）"""
        return self.price_fen // 50

    def to_state_id(self, amount_fen: int) -> int:
        """
        将累计金额映射到状态编号
        
        核心逻辑：每 50分（0.5元）对应一个状态
        如果金额已超过商品价格，钳制到最大状态（接受状态）
        
        例：price=300分（3元）
            0分   → S0   （初始）
            50分  → S1   （投了0.5元）
            150分 → S3   （投了1.5元）
            300分 → S6   （接受状态，出货）
            350分 → S6   （超出，钳制到接受状态）
        """
        return min(amount_fen // 50, self.max_state_id)

    @property
    def current_state(self) -> str:
        """当前状态编号，如 'S0', 'S3', 'S6'"""
        return f"S{self.to_state_id(self.inserted_fen)}"

    @property
    def is_accept_state(self) -> bool:
        """当前是否处于接受状态（已投金额 ≥ 商品价格）"""
        return self.inserted_fen >= self.price_fen

    @property
    def change_fen(self) -> int:
        """找零金额（分）"""
        return max(0, self.inserted_fen - self.price_fen)

    def transition_table(self) -> list[dict]:
        """
        生成完整的 DFA 状态转移表
        
        Returns:
            转移表列表，每项包含：
            - state: 当前状态
            - meaning: 状态含义
            - on_05: 投入0.5元后的转移目标
            - on_10: 投入1元后的转移目标
            - is_accept: 是否为接受状态
        """
        table = []
        n = self.max_state_id
        for i in range(n + 1):
            sid = f"S{i}"
            if i == 0:
                meaning = "初始（¥0.0）"
            elif i == n:
                meaning = "接受（出货）"
            else:
                meaning = f"¥{(i * 50 / 100):.1f}"

            table.append({
                "state": sid,
                "meaning": meaning,
                "on_05": f"S{min(i + 1, n)}",    # δ(Sᵢ, 0.5元)
                "on_10": f"S{min(i + 2, n)}",    # δ(Sᵢ, 1元)
                "is_accept": i == n
            })
        return table

    # ──────────────────────────────────────────────
    #  DFA 操作：投币
    # ──────────────────────────────────────────────

    def insert_coin(self, coin_fen: int) -> dict:
        """
        投入硬币，触发 DFA 状态转移
        
        这是 DFA 的核心操作：每次投币就是一次状态转移
        δ(current_state, coin) → next_state
        
        Args:
            coin_fen: 硬币面额（分），5=0.5元, 10=1元
            
        Returns:
            dict 包含本次转移的完整信息：
            - from_state: 转移前状态
            - to_state:   转移后状态
            - coin:       投入的硬币
            - inserted:   累计已投金额
            - is_accept:  是否进入接受状态
            - message:    人类可读的描述
        """
        if coin_fen not in (50, 100):
            return {"message": f"错误：不支持的硬币面额 {coin_fen} 分"}

        # 记录转移前的状态
        prev_state_id = self.to_state_id(self.inserted_fen)

        # ── 核心：执行状态转移 ──
        self.inserted_fen += coin_fen
        # 钳制到接受状态（超出商品价格后不再转移）
        self.inserted_fen = min(self.inserted_fen, self.price_fen + 100)

        # 计算转移后的状态
        new_state_id = self.to_state_id(self.inserted_fen)
        is_accept = self.is_accept_state

        # 构造转移记录
        record = {
            "step": len(self.history) + 1,
            "from_state": f"S{prev_state_id}",
            "to_state": f"S{new_state_id}",
            "coin": coin_fen,
            "coin_label": "0.5元" if coin_fen == 50 else "1元",
            "inserted_fen": self.inserted_fen,
            "inserted_display": f"¥{self.inserted_fen / 100:.1f}",
            "is_accept": is_accept,
            "message": ""
        }

        if is_accept:
            change = self.change_fen
            record["message"] = (
                f"✅ δ({record['from_state']}, {record['coin_label']}) → "
                f"{record['to_state']}  |  已投 ¥{self.inserted_fen / 100:.1f}，"
                f"出货！找零 ¥{change / 100:.1f}"
            )
        else:
            still_need = self.price_fen - self.inserted_fen
            record["message"] = (
                f"δ({record['from_state']}, {record['coin_label']}) → "
                f"{record['to_state']}  |  已投 ¥{self.inserted_fen / 100:.1f}，"
                f"还需 ¥{still_need / 100:.1f}"
            )

        self.history.append(record)
        return record

    def reset(self):
        """重置 DFA 到初始状态"""
        self.inserted_fen = 0
        self.history.clear()

    # ──────────────────────────────────────────────
    #  DFA 形式化定义（打印）
    # ──────────────────────────────────────────────

    def print_definition(self):
        """打印 DFA 的形式化五元组定义"""
        n = self.max_state_id
        print(f"\n{'='*55}")
        print(f"  DFA 形式化定义 M = (Q, Σ, δ, q₀, F)")
        print(f"{'='*55}")
        print(f"  商品：{self.product_name}  价格：¥{self.price_fen/100:.1f}")
        print(f"  ───────────────────────────────────────")
        print(f"  Q  = {{ S0, S1, ..., S{n} }}  （共 {n+1} 个状态）")
        print(f"  Σ  = {{ 0.5元, 1元 }}  （输入字母表）")
        print(f"  q₀ = S0  （初始状态，已投 ¥0.0）")
        print(f"  F  = {{ S{n} }}  （接受状态，已投 ≥ ¥{self.price_fen/100:.1f}，出货）")
        print(f"  δ  = 转移函数（见转移表）")
        print(f"{'='*55}\n")

    def print_transition_table(self):
        """打印状态转移表"""
        table = self.transition_table()
        print(f"\n{'状态':<8} {'含义':<14} {'投入0.5元':<12} {'投入1元':<12}")
        print("─" * 50)
        for row in table:
            acc = " ★" if row["is_accept"] else ""
            print(f"{row['state']:<8} {row['meaning']:<14} "
                  f"{row['on_05']:<12} {row['on_10']:<12}{acc}")

    def print_history(self):
        """打印完整的状态转移历史"""
        if not self.history:
            print("  （暂无转移记录）")
            return
        print(f"\n{'步骤':<6} {'转移':<30} {'说明'}")
        print("─" * 70)
        for r in self.history:
            transition = f"{r['from_state']} ─[{r['coin_label']}]─▶ {r['to_state']}"
            print(f"  {r['step']:<4} {transition:<30} {r['message'].split('|')[-1].strip()}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  演示：模拟一次完整的购买过程
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if __name__ == "__main__":
    # ── 示例1：购买 3 元可乐 ──
    print("\n" + "【示例1】购买可乐（¥3.0）".center(55, "═"))
    
    dfa = VendingMachineDFA(product_name="可乐", price_fen=300)
    dfa.print_definition()
    dfa.print_transition_table()

    print("\n" + "开始投币：".center(40, "─"))
    for coin in [100, 100, 100]:  # 投入 3 枚 1 元（每枚100分）
        result = dfa.insert_coin(coin)
        print(f"  投入 {result['coin_label']} → {result['message']}")

    dfa.print_history()

    # ── 示例2：购买 1.5 元矿泉水（不同状态规模） ──
    print("\n\n" + "【示例2】购买矿泉水（¥1.5）".center(55, "═"))
    
    dfa2 = VendingMachineDFA(product_name="矿泉水", price_fen=150)
    dfa2.print_definition()
    dfa2.print_transition_table()

    print("\n" + "开始投币：".center(40, "─"))
    for coin in [50, 100]:  # 投入 0.5元（50分）+ 1元（100分）
        result = dfa2.insert_coin(coin)
        print(f"  投入 {result['coin_label']} → {result['message']}")

    dfa2.print_history()
