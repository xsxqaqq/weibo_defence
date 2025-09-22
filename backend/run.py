import os
import sys


def _resolve_path(*parts):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base_dir, *parts))


def main():
    # 允许从项目根/当前目录运行
    code_dir = _resolve_path()
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)

    from app_pkg import create_app
    app = create_app()
    app.run(debug=True, port=5000)


if __name__ == '__main__':
    main()


