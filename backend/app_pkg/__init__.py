import os
import sys
from flask import Flask
from flask_cors import CORS


def _resolve_path(*parts):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base_dir, *parts))


def create_app():
    # 让本包能导入到同级目录下的现有模块（如 weibo_api、spider 等）
    code_dir = _resolve_path("..")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)

    # 指定模板与静态资源目录，保持与原工程一致
    template_folder = _resolve_path("..", "templates")
    static_folder = _resolve_path("..", "static")

    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
    # 仅为 /api/* 开放跨域，并允许携带 Cookie（用于会话）
    CORS(app, supports_credentials=True, resources={
        r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}
    })

    # 使用与原应用一致的 session 密钥
    app.secret_key = os.environ.get('APP_SECRET', 'caw465zxc156e4a6w4e5dzxzvc1fdsdad')

    # 注册蓝图并初始化数据库
    from .routes import main_bp, init_db
    from .api import api_bp
    init_db()
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    return app


