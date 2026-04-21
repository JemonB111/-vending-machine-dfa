"""
有穷自动机（DFA）核心引擎
应用场景：自动售卖机投币出货控制系统
单瓶饮料定价 3 元，支持 0.5 元和 1 元硬币投币
"""

# =================== DFA 状态定义 ===================
# 状态用累计投币金额（单位：角）表示，避免浮点精度问题
# S0=0角, S1=5角, S2=10角, S3=15角, S4=20角, S5=25角, S6=≥30角(接受状态)

STATES = {
    'S0': {'label': 'S0', 'amount': 0,  'desc': '0 元（初始状态）', 'is_accept': False},
    'S1': {'label': 'S1', 'amount': 5,  'desc': '0.5 元', 'is_accept': False},
    'S2': {'label': 'S2', 'amount': 10, 'desc': '1 元', 'is_accept': False},
    'S3': {'label': 'S3', 'amount': 15, 'desc': '1.5 元', 'is_accept': False},
    'S4': {'label': 'S4', 'amount': 20, 'desc': '2 元', 'is_accept': False},
    'S5': {'label': 'S5', 'amount': 25, 'desc': '2.5 元', 'is_accept': False},
    'S6': {'label': 'S6', 'amount': 30, 'desc': '≥3 元（出货！）', 'is_accept': True},
}

INITIAL_STATE = 'S0'
ACCEPT_STATE = 'S6'
PRICE_FEN = 30  # 价格（角）

# =================== 状态转移表 ===================
# 格式：transition[当前状态][输入] = 下一状态
TRANSITION_TABLE = {
    'S0': {'0.5': 'S1', '1': 'S2'},
    'S1': {'0.5': 'S2', '1': 'S3'},
    'S2': {'0.5': 'S3', '1': 'S4'},
    'S3': {'0.5': 'S4', '1': 'S5'},
    'S4': {'0.5': 'S5', '1': 'S6'},
    'S5': {'0.5': 'S6', '1': 'S6'},
    'S6': {'0.5': 'S6', '1': 'S6'},  # 已接受，继续累积（用于计算找零）
}

# =================== DFA 核心类 ===================
class VendingMachineDFA:
    def __init__(self):
        self.reset()

    def reset(self):
        """重置到初始状态"""
        self.current_state = INITIAL_STATE
        self.total_inserted = 0  # 本轮累计投入（角）
        self.history = []        # 操作历史

    def insert_coin(self, coin: str) -> dict:
        """
        投入硬币，执行状态转移
        :param coin: '0.5' 或 '1'（元）
        :return: 包含转移结果、当前状态、是否出货等信息的字典
        """
        if coin not in ('0.5', '1'):
            return {'error': '无效硬币，仅支持 0.5 元或 1 元'}

        prev_state = self.current_state
        coin_fen = 5 if coin == '0.5' else 10

        # 执行状态转移
        next_state = TRANSITION_TABLE[self.current_state][coin]
        self.current_state = next_state
        self.total_inserted += coin_fen

        result = {
            'prev_state': prev_state,
            'coin': coin,
            'coin_fen': coin_fen,
            'next_state': next_state,
            'total_inserted': self.total_inserted,
            'total_inserted_yuan': self.total_inserted / 10,
            'is_accept': STATES[next_state]['is_accept'],
            'dispensed': False,
            'change': 0,
            'message': '',
        }

        # 进入接受状态 → 出货
        if STATES[next_state]['is_accept']:
            change_fen = self.total_inserted - PRICE_FEN
            result['dispensed'] = True
            result['change'] = change_fen / 10
            result['message'] = f'✅ 已出货！找零 {change_fen / 10:.1f} 元，重置机器。'
            self.history.append(result.copy())
            self.reset()
        else:
            remaining = (PRICE_FEN - self.total_inserted) / 10
            result['message'] = f'已投入 {self.total_inserted / 10:.1f} 元，还需 {remaining:.1f} 元'
            self.history.append(result.copy())

        return result

    def get_state_info(self) -> dict:
        """获取当前状态信息"""
        state = STATES[self.current_state]
        remaining = max(0, (PRICE_FEN - self.total_inserted)) / 10
        return {
            'current_state': self.current_state,
            'label': state['label'],
            'desc': state['desc'],
            'total_inserted': self.total_inserted / 10,
            'remaining': remaining,
            'is_accept': state['is_accept'],
        }

    def get_dfa_definition(self) -> dict:
        """返回完整 DFA 定义（供前端可视化使用）"""
        return {
            'states': STATES,
            'initial_state': INITIAL_STATE,
            'accept_state': ACCEPT_STATE,
            'transition_table': TRANSITION_TABLE,
            'inputs': ['0.5', '1'],
            'price': PRICE_FEN / 10,
        }


# =================== 命令行测试模式 ===================
if __name__ == '__main__':
    print("=" * 50)
    print("  有穷自动机 - 自动售卖机模拟（命令行模式）")
    print("=" * 50)
    print("输入 '0.5' 或 '1' 投币，输入 'r' 重置，'q' 退出\n")

    dfa = VendingMachineDFA()
    info = dfa.get_state_info()
    print(f"当前状态: {info['current_state']} | 已投入: {info['total_inserted']} 元 | 还需: {info['remaining']} 元")

    while True:
        cmd = input(">>> ").strip()
        if cmd == 'q':
            break
        elif cmd == 'r':
            dfa.reset()
            print("已重置到初始状态 S0")
        elif cmd in ('0.5', '1'):
            result = dfa.insert_coin(cmd)
            print(f"  {result['prev_state']} --[{cmd}元]--> {result['next_state']}")
            print(f"  {result['message']}")
            if not result['dispensed']:
                info = dfa.get_state_info()
                print(f"  当前状态: {info['current_state']} | 已投入: {info['total_inserted']} 元 | 还需: {info['remaining']} 元")
        else:
            print("  无效输入，请输入 '0.5'、'1'、'r' 或 'q'")
