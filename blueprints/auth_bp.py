from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # 如果用户已经登录，直接送回工作台
    if current_user.is_authenticated:
        return redirect(url_for('main.workspace'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # 基础校验
        if not username or not password:
            flash('用户名和密码不能为空', 'error')
            return redirect(url_for('auth.register'))
            
        if password != confirm_password:
            flash('两次输入的密码不一致', 'error')
            return redirect(url_for('auth.register'))

        # 检查数据库中是否已存在该用户
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('该用户名已被注册，请换一个', 'error')
            return redirect(url_for('auth.register'))

        # 核心：创建新用户并进行哈希加密（绝不能存明文）
        new_user = User(username=username)
        new_user.set_password(password) # 这里调用了我们在 models.py 中写的加密方法
        
        db.session.add(new_user)
        db.session.commit()

        flash('注册成功！请登录以开启智能分析之旅。', 'success')
        return redirect(url_for('auth.login'))

    # GET 请求则渲染注册页面
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.workspace'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 数据库查询比对
        user = User.query.filter_by(username=username).first()
        
        # 校验密码是否匹配
        if user and user.check_password(password):
            login_user(user) # 这一步让 Flask 记住该用户的登录状态
            return redirect(url_for('main.workspace'))
        else:
            flash('用户名或密码错误，请重试。', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required # 只有登录的用户才能注销
def logout():
    logout_user() # 清除登录状态
    flash('您已安全退出登录。', 'success')
    return redirect(url_for('main.home'))