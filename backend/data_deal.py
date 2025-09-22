import jieba,math
import jieba.analyse
# ’analyse.extract.tags‘
import re
import os

from flask import jsonify


def _strip_tags(text: str) -> str:
    # 去除 HTML 标签并压缩空白
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# 使用项目根路径，避免工作目录变化导致找不到文件
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(BASE_DIR, 'spider_data', 'data', 'data.txt')




def extract_content_between_tags_from_text(raw_text: str) -> str:
    # 预处理换行与 <br />
    content = raw_text.replace('<br />', '\n').replace('<br/>', '\n')
    # 使用多行/跨行匹配，定位以“微博内容：”开头到下一条以“点赞数：/评论数：/转发数：”开头之间
    pattern = r'^微博内容\s*[:：]\s*(.+?)(?:\r?\n)(?:点赞数|评论数|转发数)\s*[:：]'
    matches = re.findall(pattern, content, flags=re.DOTALL | re.MULTILINE)
    cleaned_snippets = []
    for m in matches:
        text = _strip_tags(m)
        if text:
            cleaned_snippets.append(text)
    return '\n'.join(cleaned_snippets)


def detect_text_risks(text: str):
    # 简易黑名单（可自行扩充/外置到文件）
    blacklist = [
        '赌球', '博彩', '代刷', '代考', '开票', '发票', '黄赌毒', '裸聊', '约炮', '情色', '涉政',
        '辱骂', '诈骗', '欺诈', '赌博', '黑客', '外挂', '成人', '违法', '违禁', '毒品', '枪支'
    ]
    # 典型广告/联系方式/可疑链接正则
    patterns = {
        'url': r'(https?://|www\.)[\w\-]+(\.[\w\-]+)+[\w\-./?%&=]*',
        'qq': r'QQ\s*[:：]?\s*\d{6,}',
        'wx': r'(微信|vx|vx:)\s*[:：]?\s*[A-Za-z0-9_\-]{4,}',
        'phone': r'(?<!\d)1[3-9]\d{9}(?!\d)',
        'ad': r'(低价|优惠|促销|返利|代购|代理|私聊|引流|关注我|私信|薅羊毛)'
    }

    hits = []
    # 命中黑名单词
    for word in blacklist:
        if word in text:
            hits.append({'type': 'blacklist', 'match': word})
    # 命中正则
    for name, pat in patterns.items():
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            seg = m.group(0)
            hits.append({'type': name, 'match': seg})
    return hits


def get_keywords():
    # 从原始抓取结果读取 -> 纯内存处理
    try:
        with open(DEFAULT_INPUT, 'r', encoding='utf-8') as file:
            raw = file.read()
    except FileNotFoundError:
        raw = ''
    str_text = extract_content_between_tags_from_text(raw)
    if not str_text.strip():
        return jsonify({
            'keywords1': [],
            'keywords_top': [],
            'total': 0,
            'get_cnt': 0,
            'keywords_top1': [],
            'risk_hits': []
        })
    keywords1 = jieba.analyse.extract_tags(str_text)
    keywords_top = jieba.analyse.extract_tags(str_text, topK=3)
    total = len(list(jieba.cut(str_text)))
    get_cnt = math.ceil(total * 0.02)  # 向上取整
    keywords_top1 = jieba.analyse.extract_tags(str_text, topK=get_cnt)
    risk_hits = detect_text_risks(str_text)
    result = {
        'keywords1': keywords1,
        'keywords_top': keywords_top,
        'total': total,
        'get_cnt': get_cnt,
        'keywords_top1': keywords_top1,
        'risk_hits': risk_hits
    }
    return jsonify(result)

