import os
from dotenv import load_dotenv

# 【最关键的一步】：强制加载 .env 环境变量，必须在导入其他本地文件之前！
load_dotenv()

from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import pandas as pd
import os
from flask_login import LoginManager
from models import db, User
from flask import Flask, request, jsonify, session, Response  # <-- 确保里面有 session
# 1. 引入所有的蓝图
from blueprints.main_bp import main_bp 
from blueprints.auth_bp import auth_bp  # <-- 就是这句，告诉 app 去哪里找 auth_bp
from flask import Flask, render_template, jsonify, session, request
app = Flask(__name__)

# 2. 基础配置
app.config['UPLOAD_FOLDER'] = 'data/'
app.config['SECRET_KEY'] = 'eduenv_super_secret_key_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///eduenv.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 3. 初始化数据库和登录管理器
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# 4. 注册蓝图 (必须在 app 实例化之后，但在启动之前)
app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)  # <-- 就是这句，正式把 /login 和 /register 挂载到网站上

# 5. 创建数据库表
with app.app_context():
    db.create_all()

# ========== 原有的 API 路由 ==========

import numpy as np

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "无文件"})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "未选择文件"})

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # === 核心修复：把文件名存入当前用户的 session 会话中 ===
    session['current_file'] = filename
    
    return jsonify({"status": "success", "filename": filename})
# ==========================================
# 升级版：关系图谱数据挖掘接口 (带复杂网络特征)
# ==========================================
@app.route('/api/get_graph_data', methods=['GET'])
def get_graph_data():
    from flask import session
    import numpy as np
    
    filename = session.get('current_file')
    if not filename:
        return jsonify({"status": "error", "message": "尚未发现数据，请先在工作台上传数据文件。"})
        
    csv_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(csv_path):
        return jsonify({"status": "error", "message": "数据文件已丢失，请重新上传。"})
        
    try:
        try:
            df = pd.read_csv(csv_path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(csv_path, encoding='gb18030')
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.empty or numeric_df.shape[1] < 2:
            return jsonify({"status": "error", "message": "数值列不足。"})

        corr_matrix = numeric_df.corr()
        columns = corr_matrix.columns.tolist()
        
        nodes_dict = {col: {"name": col, "degree": 0} for col in columns}
        links = []

        for i in range(len(columns)):
            for j in range(i + 1, len(columns)):
                col1 = columns[i]
                col2 = columns[j]
                weight = corr_matrix.iloc[i, j]
                
                if abs(weight) > 0.3:
                    nodes_dict[col1]["degree"] += 1
                    nodes_dict[col2]["degree"] += 1
                    
                    # === 核心修复：强制转为 Python 原生的 bool 和 float 类型 ===
                    is_positive = bool(weight > 0) 
                    py_weight = float(round(weight, 3))
                    
                    line_color = '#e74c3c' if is_positive else '#3498db' 
                    line_type = 'solid' if is_positive else 'dashed'
                    
                    links.append({
                        "source": col1, 
                        "target": col2,
                        "lineStyle": { 
                            "width": float(abs(weight) * 6), # 这里也强转一下以防万一
                            "color": line_color,
                            "type": line_type
                        },
                        "value": py_weight,
                        "is_positive": is_positive
                    })
        
        # 2. 格式化节点数据，根据度数动态调整大小
        nodes = []
        for col, data in nodes_dict.items():
            # 基础大小 30，每多一个强关联增加 8 的大小
            symbol_size = 30 + (data["degree"] * 8)
            nodes.append({
                "name": col, 
                "symbolSize": symbol_size,
                "itemStyle": {
                    # 核心节点（连接多）用深绿色，边缘节点用浅绿色
                    "color": '#27ae60' if data["degree"] >= 3 else '#2eaae3',
                    "shadowBlur": 15 if data["degree"] >= 3 else 5
                }
            })
                    
        return jsonify({"status": "success", "data": {"nodes": nodes, "links": links}})
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"挖掘引擎解析失败: {str(e)}"})

# ==========================================
# 新增：AI 基于图谱生成科研发问接口
# ==========================================
@app.route('/api/get_graph_insights', methods=['GET'])
def get_graph_insights():
    from flask import session
    from core.deepseek_agent import ask_deepseek
    import numpy as np
    
    filename = session.get('current_file')
    if not filename:
        return jsonify({"status": "error", "message": "缺失数据"})
        
    try:
        csv_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # ==========================================
        # 核心修复：引入双保险文件读取机制
        # ==========================================
        try:
            df = pd.read_csv(csv_path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(csv_path, encoding='gb18030')
        numeric_df = df.select_dtypes(include=[np.number])
        corr_matrix = numeric_df.corr()
        
        # 提取前 5 个最强的相关性组合，喂给大模型
        corr_pairs = corr_matrix.unstack().sort_values(key=abs, ascending=False).dropna()
        corr_pairs = corr_pairs[corr_pairs != 1.0].drop_duplicates().head(5)
        
        pair_descriptions = []
        for (f1, f2), val in corr_pairs.items():
            rel = "正相关" if val > 0 else "负相关"
            pair_descriptions.append(f"【{f1}】与【{f2}】呈强烈{rel} (相关系数: {val:.2f})")
            
        data_context = "\n".join(pair_descriptions)
        
        # ==========================================
# 替换 get_graph_insights 中的 prompt 部分
# ==========================================
        # 定制高逼格的 Prompt，明确要求 Markdown 且禁止写代码
        prompt = f"""
        你是一位顶尖的环境科学/资环领域的科研导师。
        系统刚刚对学生上传的数据集进行了底层挖掘，发现了以下最核心的变量纠缠关系：
        {data_context}
        
        请基于这些相关性，提出 3 个极具深度的、能够作为“研究生课题方向”的科研启发性问题。
        
        【严格格式要求】：
        1. 绝对不要输出任何 Python 代码！只输出纯文本！
        2. 问题要体现出跨变量的复杂机制探讨（例如机理分析、动力学等）。
        3. 必须严格使用以下 Markdown 格式输出：
        
        ### 💡 深度洞察 1
        **探讨方向：** 具体问题内容...
        
        ### 💡 深度洞察 2
        **探讨方向：** 具体问题内容...
        """
        
        # 调用大模型
        ai_response = ask_deepseek("请直接输出Markdown格式的科研问题", prompt)
        
        # 返回 Markdown 文本给前端
        return jsonify({"status": "success", "markdown": ai_response})
    except Exception as e:
        return jsonify({"status": "error", "message": "AI 洞察生成失败"})
# 注意在文件顶部确保有这行导入：
from flask_login import current_user
from models import db, User, History  # 确保导入了 History

# ----------------- 替换以下路由 -----------------

@app.route('/api/history', methods=['GET'])
def get_history():
    """获取当前用户的历史记录"""
    if not current_user.is_authenticated:
        return jsonify({"status": "error", "message": "未登录"})
    
    # 按照时间倒序查询该用户的所有历史记录
    histories = History.query.filter_by(user_id=current_user.id).order_by(History.created_at.desc()).all()
    history_list = [{
        "question": h.question,
        "code": h.code,
        "output_text": h.output_text,
        "plot_url": h.plot_url,
        "created_at": h.created_at.strftime("%Y-%m-%d %H:%M")
    } for h in histories]
    
    return jsonify({"status": "success", "data": history_list})


@app.route('/api/chat_stream', methods=['POST'])
def chat_stream():
    from flask import Response
    import json
    from core.code_sandbox import execute_code
    
    data = request.json
    user_question = data.get('question')
    filename = data.get('filename')
    
    # 获取当前用户的 ID，因为生成器是在另一个线程上下文运行，必须提前获取
    current_user_id = current_user.id if current_user.is_authenticated else None
    
    csv_path = None
    data_info = "暂无数据"
    if filename:
        csv_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        try:
            # 首先尝试用 utf-8 编码读取
            df = pd.read_csv(csv_path, encoding='utf-8')
        except UnicodeDecodeError:
            # 如果报错，说明是中文 GBK 编码（Excel导出），切换为 gb18030 读取（比gbk更全面）
            df = pd.read_csv(csv_path, encoding='gb18030')
        
        # === 核心修改：不仅告诉它列名，还给它看前 3 行的真实数据 ===
        # 使用 to_markdown() 或 to_dict() 可以让 AI 极好地理解数据长什么样
        sample_data = df.head(3).to_markdown() 
        data_info = f"文件名: {filename}\n列名: {list(df.columns)}\n数据总行数: {df.shape[0]}\n\n【前3行数据样例】:\n{sample_data}"

    def generate():
        full_code = ""
        from core.deepseek_agent import ask_deepseek_stream 
        
        for chunk_text in ask_deepseek_stream(user_question, data_info):
            full_code += chunk_text
            yield json.dumps({"type": "stream", "content": chunk_text}) + "\n"
        
        yield json.dumps({"type": "executing"}) + "\n"
        
        plot_url = None
        output_str = ""
        
        if csv_path:
            exec_result = execute_code(full_code, csv_path)
            
            if exec_result['status'] == 'success':
                output_str = exec_result['output'].replace('\n', '<br>') if exec_result['output'] else "✅ 图表建模完成。"
                text_output = f"<b>💡 分析结论：</b><br>{output_str}"
                
                # 获取唯一文件名拼接 URL
                if 'plot_filename' in exec_result:
                    plot_path = os.path.join('static', 'outputs', exec_result['plot_filename'])
                    if os.path.exists(plot_path):
                        plot_url = f"/static/outputs/{exec_result['plot_filename']}"
            else:
                text_output = f"❌ <b>代码执行失败：</b><br>{exec_result['error_msg']}"
        else:
            text_output = "⚠️ 未找到数据集文件。"

        # === 核心：存入数据库 ===
        if current_user_id:
            with app.app_context(): # 必须开启应用上下文才能操作数据库
                new_history = History(
                    user_id=current_user_id,
                    question=user_question,
                    code=full_code,
                    output_text=text_output,
                    plot_url=plot_url
                )
                db.session.add(new_history)
                db.session.commit()

        yield json.dumps({
            "type": "done",
            "output": text_output,
            "plot_url": plot_url
        }) + "\n"

    return Response(generate(), mimetype='application/x-ndjson')


@app.route('/dashboard')
def dashboard():
    from flask import render_template  # <--- 直接加在函数内部第一行
    return render_template('dashboard.html')

@app.route('/api/get_dashboard_data', methods=['GET'])
def get_dashboard_data():
    from flask import session
    import os
    import pandas as pd
    
    filename = session.get('current_file') # 确保用户已经上传了污水处理厂数据
    if not filename:
        return jsonify({"status": "error", "message": "缺失数据，请先上传文件"})
        
    csv_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    try:
        # 使用我们的双保险读取机制
        try:
            df = pd.read_csv(csv_path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(csv_path, encoding='gb18030')
            
        # 简单的数据清洗：假设我们要画 COD 的对比图
        # 这里用伪代码逻辑，你需要根据实际 CSV 格式微调：
        # 提取进口数据
        inlet_df = df[df['排口名称'].str.contains('进口')].head(24) # 取前24小时
        # 提取出口数据
        outlet_df = df[df['排口名称'].str.contains('排口')].head(24)
        
        # 提取时间和值转为 list 传给前端
        times = inlet_df['数据时间'].tolist()
        inlet_cod = inlet_df['COD浓度值(mg/l)'].tolist()
        outlet_cod = outlet_df['COD浓度值(mg/l)'].tolist()
        
        return jsonify({
            "status": "success", 
            "times": times,
            "inlet_cod": inlet_cod,
            "outlet_cod": outlet_cod
        })
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == '__main__':
    app.run(debug=True)