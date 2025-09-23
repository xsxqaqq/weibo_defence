import os
import tempfile
import time
from datetime import datetime

import sqlite3
from flask import Blueprint, request, jsonify, session
from harmful_detect import detect_harmful

import choose_quote
import data_deal
import hot_search_spider
import spider
import weibo_api
from pic_detec import Nude


api_bp = Blueprint('api', __name__, url_prefix='/api')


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


@api_bp.post('/login')
def api_login():
    data = request.get_json(silent=True) or {}
    admin_name = data.get('adminName') or request.form.get('adminName')
    admin_pwd = data.get('adminPwd') or request.form.get('adminPwd')
    if not admin_name or not admin_pwd:
        return jsonify({'status': 'fail', 'message': 'missing credentials'}), 400
    sql = "select id from users where username= ? and password= ?"
    res = execute(sql, admin_name, admin_pwd)
    if res:
        session['username'] = admin_name
        return jsonify({'status': 'success', 'username': admin_name})
    return jsonify({'status': 'fail'}), 401


@api_bp.post('/logout')
def api_logout():
    if session.get('username'):
        session.pop('username', None)
    return jsonify({'status': 'success'})


@api_bp.get('/me')
def api_me():
    return jsonify({'username': session.get('username')})


@api_bp.get('/hot_search')
def api_hot_search():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    try:
        hot_search_data = hot_search_spider.spider_main(20) or []
    except Exception:
        hot_search_data = []
    return jsonify({
        'items': hot_search_data,
        'currentTime': datetime.now().strftime('%Y年%m月%d日 %H:%M')
    })


@api_bp.get('/keywords')
def api_keywords():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    # 若没有已选择的用户，则返回空，保持与爬取内容一致
    if not session.get('current_user_id'):
        return jsonify({
            'empty': True,
            'keywords1': [],
            'keywords_top': [],
            'total': 0,
            'get_cnt': 0,
            'keywords_top1': [],
            'risk_hits': []
        })
    # 包装原有返回，附加 empty=False
    try:
        resp = data_deal.get_keywords()  # Flask Response
        data = resp.get_json(silent=True) if hasattr(resp, 'get_json') else None
        if isinstance(data, dict):
            data['empty'] = False
            return jsonify(data)
        return resp
    except Exception as _e:
        return jsonify({'empty': True, 'keywords1': [], 'keywords_top': [], 'total': 0, 'get_cnt': 0, 'keywords_top1': [], 'risk_hits': []})


@api_bp.post('/detect')
def api_detect_nudity():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    if 'image' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    temp_fd, temp_path = tempfile.mkstemp(suffix='.jpg')
    os.close(temp_fd)
    try:
        with open(temp_path, 'wb') as f:
            f.write(file.read())
        n = Nude(temp_path)
        n.parse()
        result = n.result
        inspect = n.inspect()
        return jsonify({'result': result, 'inspect': inspect})
    except Exception as e:
        return jsonify({'error': 'detect_failed', 'message': str(e)}), 500
    finally:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass

@api_bp.route('/detect_harmful', methods=['POST'])
def api_detect_harmful():
    data = request.json
    text = data.get('text')
    if not text:
        return jsonify({'error': '缺少微博内容'}), 400
    result = detect_harmful(text)
    return jsonify({'result': result})

@api_bp.route('/weibo_list', methods=['GET'])
def weibo_list():
    data_file = os.path.join(os.path.dirname(__file__), '../spider_data/data/data.txt')
    weibo_list = []
    with open(data_file, encoding='utf-8') as f:
        lines = f.readlines()
    for line in lines:
        if line.startswith('微博内容：'):
            content = line.replace('微博内容：', '').strip()
            weibo_list.append({'content': content})
    return jsonify(weibo_list)

@api_bp.get('/spider_info')
def api_get_spider_info():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    # 若没有选择/查询过用户，则返回空白，保持与用户信息页状态一致
    current_user_id = session.get('current_user_id')
    if not current_user_id:
        return jsonify({'content': '', 'empty': True})
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_file = os.path.join(base_dir, 'spider_data', 'data', 'data.txt')
        with open(data_file, 'r', encoding='utf-8') as file:
            content = file.read()
        return jsonify({'content': content, 'empty': False, 'user_id': current_user_id})
    except FileNotFoundError:
        return jsonify({'content': '', 'empty': True})


@api_bp.post('/user_info')
def api_get_user_info():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    user_id = data.get('id') or request.form.get('id')
    if not user_id:
        return jsonify({})
    user_info = spider.get_userInfo(user_id)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    directory = os.path.join(base_dir, 'spider_data', 'data')
    os.makedirs(directory, exist_ok=True)
    file_path = os.path.join(directory, 'data.txt')
    spider.get_weibo(user_id, file_path)
    # 将本次查询的用户写入会话，供 /api/spider_info 判断
    session['current_user_id'] = user_id
    session['current_user_info'] = user_info
    return jsonify(user_info)


@api_bp.get('/user_info')
def api_get_user_info_cached():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    info = session.get('current_user_info') or {}
    user_id = session.get('current_user_id') or ''
    return jsonify({'user_id': user_id, 'user_info': info})


@api_bp.post('/clear_user')
def api_clear_user():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    session.pop('current_user_id', None)
    session.pop('current_user_info', None)
    return jsonify({'status': 'cleared'})


@api_bp.post('/send')
def api_send():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    topic = data.get('topic') or request.form.get('topic')
    content = data.get('content') or request.form.get('content')
    if not topic or not content:
        return jsonify({'error': 'missing params'}), 400
    weibo_api.send(content+'#'+topic+'#')
    return jsonify({'status': 'success'})


@api_bp.post('/muti_send')
def api_muti_send():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    topic = data.get('topic') or request.form.get('topic')
    if not topic:
        return jsonify({'error': 'missing params'}), 400
    for i in range(0, 5):
        weibo_api.send(choose_quote.choose_quote('quotes.txt') + '#'+topic+'#')
        time.sleep(1)
    return jsonify({'status': 'success'})


@api_bp.post('/comment')
def api_comment():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    weibo_id = data.get('id') or request.form.get('id')
    content = data.get('content') or request.form.get('content')
    if not weibo_id or not content:
        return jsonify({'error': 'missing params'}), 400
    weibo_api.comment(content, weibo_id)
    return jsonify({'status': 'success', 'detailUrl': f"https://m.weibo.cn/detail/{weibo_id}"})


@api_bp.post('/muti_comment')
def api_muti_comment():
    if not session.get('username'):
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    weibo_id = data.get('id') or request.form.get('id')
    if not weibo_id:
        return jsonify({'error': 'missing params'}), 400
    for i in range(0, 5):
        weibo_api.comment(choose_quote.choose_quote('quotes.txt'), weibo_id)
        time.sleep(1)
    return jsonify({'status': 'success', 'detailUrl': f"https://m.weibo.cn/detail/{weibo_id}"})



