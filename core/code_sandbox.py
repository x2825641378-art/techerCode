import pandas as pd
import io
import sys
import os
import re
import uuid
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 屏蔽因特殊字符（如立方符号³）缺失产生的烦人警告
warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def execute_code(code_str, csv_path):
    match = re.search(r'```python(.*?)```', code_str, re.DOTALL)
    clean_code = match.group(1).strip() if match else code_str.replace("```", "").strip()

    old_stdout = sys.stdout
    redirected_output = sys.stdout = io.StringIO()
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding='gb18030')

    unique_id = uuid.uuid4().hex[:8]
    save_filename = f"plot_{unique_id}.png"
    save_path = os.path.join('static', 'outputs', save_filename)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    # ==========================================
    # 核心黑科技：猴子补丁 (Monkey Patch) 劫持法
    # ==========================================
    original_savefig = plt.savefig
    original_show = plt.show

    # 定义我们自己的强制保存函数
    def hijacked_savefig(*args, **kwargs):
        # 无论 AI 传进来的保存路径是什么，统统丢弃，强行换成我们的唯一历史路径
        original_savefig(save_path, bbox_inches='tight', dpi=300)

    def hijacked_show(*args, **kwargs):
        # 如果 AI 企图弹窗显示，直接拦截并转为静默保存
        original_savefig(save_path, bbox_inches='tight', dpi=300)

    # 掉包 matplotlib 的原生方法
    plt.savefig = hijacked_savefig
    plt.show = hijacked_show

    exec_env = { 'pd': pd, 'df': df, 'plt': plt, 'os': os, 'SAVE_PATH': save_path }

    try:
        exec(clean_code, exec_env)

        # 兜底保障：如果 AI 画了图，但连 plt.show 和 plt.savefig 都没写
        if plt.get_fignums() and not os.path.exists(save_path):
            original_savefig(save_path, bbox_inches='tight', dpi=300)

        output_text = redirected_output.getvalue()
        return {"status": "success", "output": output_text, "clean_code": clean_code, "plot_filename": save_filename}

    except Exception as e:
        return {"status": "error", "error_msg": str(e), "clean_code": clean_code}

    finally:
        sys.stdout = old_stdout
        # 必须把掉包的方法恢复原样，以免污染下一次请求的内存空间
        plt.savefig = original_savefig
        plt.show = original_show
        plt.close('all')