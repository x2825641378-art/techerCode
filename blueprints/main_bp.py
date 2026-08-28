from flask import Blueprint, render_template, session # <-- 确保引入 session

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    return render_template('main.html')

@main_bp.route('/workspace')
def workspace():
    # === 核心修复：获取 session 中的文件名，传递给 HTML 模板 ===
    current_file = session.get('current_file', '')
    return render_template('index.html', current_file=current_file)

@main_bp.route('/mining')
def mining():
    return render_template('mining.html')