"""
Flask 后端服务
提供 RESTful API，供前端调用 DFA 引擎
"""
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from dfa_engine import VendingMachineDFA

app = Flask(__name__)
CORS(app)

# 全局 DFA 实例（单用户本地演示，生产环境应用 session 隔离）
dfa = VendingMachineDFA()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/dfa', methods=['GET'])
def get_dfa_definition():
    """返回 DFA 的完整定义（状态、转移表等），供前端绘图"""
    return jsonify(dfa.get_dfa_definition())


@app.route('/api/state', methods=['GET'])
def get_state():
    """获取当前状态信息"""
    return jsonify(dfa.get_state_info())


@app.route('/api/insert', methods=['POST'])
def insert_coin():
    """
    投币接口
    请求体：{ "coin": "0.5" } 或 { "coin": "1" }
    """
    data = request.get_json()
    if not data or 'coin' not in data:
        return jsonify({'error': '请提供 coin 参数（"0.5" 或 "1"）'}), 400

    result = dfa.insert_coin(str(data['coin']))
    return jsonify(result)


@app.route('/api/reset', methods=['POST'])
def reset():
    """重置 DFA 到初始状态"""
    dfa.reset()
    return jsonify({'success': True, 'message': '已重置到初始状态 S0', **dfa.get_state_info()})


@app.route('/api/history', methods=['GET'])
def get_history():
    """获取本轮操作历史"""
    return jsonify({'history': dfa.history})


if __name__ == '__main__':
    print("启动中...")
    print("请在浏览器打开: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
