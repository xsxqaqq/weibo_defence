import os
import time
from datetime import datetime

import sqlite3
from flask import Blueprint, render_template, redirect, url_for, request, jsonify, session

# 复用原有模块实现，保持行为一致
import choose_quote
import data_deal
import hot_search_spider
import spider
import weibo_api
from pic_detec import Nude


main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def home():
    if session.get('username') is None:
        return redirect(url_for('main.login'))
    else:
        return redirect(url_for('main.index'))


@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        admin_name = request.form.get('adminName')
        admin_pwd = request.form.get('adminPwd')
        sql = "select id from users where username= ? and password= ?"
        res = execute(sql, admin_name, admin_pwd)
        if res:
            session['username'] = admin_name
            return jsonify({'status': 'success', 'redirect_url': 'index'})
        else:
            return jsonify({'status': 'fail'})
    else:
        # 前端交由 Vite/SPA 负责
        return redirect('http://127.0.0.1:5173/login')


@main_bp.route('/logout', methods=['POST'])
def logout():
    if request.method == 'POST' and session.get('username'):
        session.pop('username', None)
        return '您已成功退出登录'


@main_bp.route('/index', methods=['GET', 'POST'])
def index():
    if request.method == 'GET' and session.get('username'):
        return redirect('http://127.0.0.1:5173')
    elif request.method == 'GET' and not session.get('username'):
        return redirect('http://127.0.0.1:5173/login')


@main_bp.route('/hot_search', methods=['GET', 'POST'])
def hot_search():
    if request.method == 'GET' and session.get('username'):
        return redirect('http://127.0.0.1:5173/hot')
    elif request.method == 'GET' and not session.get('username'):
        return redirect('http://127.0.0.1:5173/login')


@main_bp.route('/send', methods=['GET', 'POST'])
def send():
    if request.method == 'GET' and session.get('username'):
        return redirect('http://127.0.0.1:5173/send')
    elif request.method == 'GET' and not session.get('username'):
        return redirect('http://127.0.0.1:5173/login')
    elif request.method == 'POST' and session.get('username'):
        topic = request.form.get('topic')
        content = request.form.get('content')
        weibo_api.send(content+'#'+topic+'#')
        response = f"发送成功！<br>详见页面：https://m.weibo.cn/"
        return response


@main_bp.route('/muti_send', methods=['POST'])
def muti_send():
    if request.method == 'POST' and session.get('username'):
        topic = request.form.get('topic')
        for i in range(0, 5):
            weibo_api.send(choose_quote.choose_quote('quotes.txt') + '#'+topic+'#')
            time.sleep(1)
        response = f"发送成功！<br>详见页面：https://m.weibo.cn/"
        return response


@main_bp.route('/comment', methods=['GET', 'POST'])
def comment():
    if request.method == 'GET' and session.get('username'):
        return redirect('http://127.0.0.1:5173/comment')
    elif request.method == 'GET' and not session.get('username'):
        return redirect('http://127.0.0.1:5173/login')
    elif request.method == 'POST' and session.get('username'):
        id = request.form.get('id')
        content = request.form.get('content')
        weibo_api.comment(content, id)
        response = f"发送成功！<br>详见页面：https://m.weibo.cn/detail/{id}"
        return response


@main_bp.route('/muti_comment', methods=['POST'])
def muti_comment():
    if request.method == 'POST' and session.get('username'):
        id = request.form.get('id')
        for i in range(0, 5):
            weibo_api.comment(choose_quote.choose_quote('quotes.txt'), id)
            time.sleep(1)
        response = f"发送成功！<br>详见页面：https://m.weibo.cn/detail/{id}"
        return response


@main_bp.route('/get_username')
def get_username():
    if session.get('username'):
        username = session.get('username')
        return jsonify({'loggedInUsername': username})


@main_bp.route('/get_keywords')
def get_keywords():
    return data_deal.get_keywords()


@main_bp.route('/detect', methods=['POST'])
def detect_nudity():
    if 'image' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        with open('temp.jpg', 'wb') as f:
            f.write(file.read())
        n = Nude('temp.jpg')
        n.parse()
        result = n.result
        inspect = n.inspect()
        os.remove('temp.jpg')
        return jsonify({'result': result, 'inspect': inspect})


@main_bp.route('/get_spider_info')
def get_spider_info():
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_file = os.path.join(base_dir, 'spider_data', 'data', 'data.txt')
        with open(data_file, 'r', encoding='utf-8') as file:
            content = file.read()
        return content
    except FileNotFoundError:
        return "文件未找到", 404


@main_bp.route('/get_user_info', methods=['GET', 'POST'])
def get_user_info():
    if request.method == 'GET' and session.get('username'):
        return redirect('http://127.0.0.1:5173/user')
    elif request.method == 'GET' and not session.get('username'):
        return redirect('http://127.0.0.1:5173/login')
    elif request.method == 'POST':
        user_id = request.form.get('id')
        if user_id:
            user_info = spider.get_userInfo(user_id)
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            directory = os.path.join(base_dir, 'spider_data', 'data')
            os.makedirs(directory, exist_ok=True)
            file_path = os.path.join(directory, 'data.txt')
            spider.get_weibo(user_id, file_path)
            return jsonify(user_info)
        else:
            return jsonify({})


def get_conn():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    var_dir = os.path.join(base_dir, 'var')
    os.makedirs(var_dir, exist_ok=True)
    db_path = os.path.join(var_dir, 'app.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    return conn, cursor


def close_conn(conn, cursor):
    if cursor:
        cursor.close()
    if conn:
        conn.close()


def execute(sql, *args):
    conn, cursor = get_conn()
    cursor.execute(sql, args)
    res = cursor.fetchall()
    conn.commit()
    close_conn(conn, cursor)
    return res


def init_db():
    conn, cursor = get_conn()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """
    )
    # 若没有任何用户，则插入一个默认管理员账号
    cursor.execute("SELECT COUNT(1) FROM users")
    row = cursor.fetchone()
    try:
        total = row[0] if row else 0
    except Exception:
        total = 0
    if total == 0:
        cursor.execute(
            "INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)",
            ("admin", "admin123"),
        )
    conn.commit()
    close_conn(conn, cursor)


