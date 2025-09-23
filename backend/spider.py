# -*- coding: utf-8 -*-
import urllib.request
import json
import requests
import os
import threading
import time
import re

# 使用相对路径：定位到项目根目录下的 spider_data 目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(BASE_DIR, 'spider_data') + os.sep

id = '5213756441494567'
proxy_addr = "122.241.72.191:808"
# 是否使用代理的开关；True=使用上面的 proxy_addr，False=直连
USE_PROXY = False
# 可选：与 weibo_api.py 一致的硬编码 Cookie 与 XSRF；也可用环境变量覆盖
COOKIE = "SCF=AriqrOmFBzxqY4hO1tDu6LcbTHnvCcs7SvYlNTOowkCvuhCsqplHBahCHIoYcgxzMjpWeCy58ykPoSOlV_Esrdw.; SINAGLOBAL=6126835716817.487.1758031785488; ULV=1758031785610:6:1:1:6126835716817.487.1758031785488:1737771872549; XSRF-TOKEN=q5nW0NYbFkVwxA7QxuaPvPxg; ALF=1761208435; SUB=_2A25F1isjDeRhGeFH6FoQ8CzEyj6IHXVmqiLrrDV8PUJbkNAbLWrgkW1Ne0BtM0zLcUJpN1m-SxSXhsOWGWnV65co; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5vDFmyL6Hm.wXLHWYR0-lg5JpX5KMhUgL.FoM4e0npehzReKz2dJLoIp7LxKML1KBLBKnLxKqL1hnLBoMN1KeReK5E1h2E; WBPSESS=3vGUpv7XYTOBkrYlADu3QRd28KP1bB1U7JP4dIGqcFwi8DreZmMNLySbmup9xytY8nDaLjBRGiSGeYuyKSeFyAhXAXZkHlla-gL2bGXPmcbjmdFeWNwCenvTO1FIUrvQnC36X1nC-1j7fOIiE1Lnfg=="
XSRF_TOKEN = "9d4a6b"
WEIBO_COOKIE = os.getenv('WEIBO_COOKIE', '').strip() or COOKIE
pic_num = 0
weibo_name = "data"


def _build_request(url):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36")
    req.add_header("Referer", "https://m.weibo.cn/")
    if WEIBO_COOKIE:
        req.add_header("Cookie", WEIBO_COOKIE)
        if XSRF_TOKEN:
            req.add_header("x-xsrf-token", XSRF_TOKEN)
    return req


def fetch_with_proxy(url, proxy_addr):
    req = _build_request(url)
    proxy = urllib.request.ProxyHandler({'http':proxy_addr, 'https':proxy_addr})
    opener = urllib.request.build_opener(proxy, urllib.request.HTTPHandler)
    data = opener.open(req, timeout=12).read().decode('utf-8', 'ignore')
    return data


def fetch_direct(url):
    req = _build_request(url)
    data = urllib.request.urlopen(req, timeout=12).read().decode('utf-8', 'ignore')
    return data


def fetch(url, retry=2):
    for attempt in range(retry + 1):
        try:
            if USE_PROXY and proxy_addr:
                return fetch_with_proxy(url, proxy_addr)
            return fetch_direct(url)
        except Exception as e:
            if attempt >= retry:
                raise e
            time.sleep(1.0)

def get_containerid(uid):
    # 优先解析接口返回；失败则回退 107603{uid}
    try:
        url='https://m.weibo.cn/api/container/getIndex?type=uid&value='+uid
        data=fetch(url)
        content=(json.loads(data) or {}).get('data') or {}
        tabs=(content.get('tabsInfo') or {}).get('tabs') or []
        for t in tabs:
            if t.get('tab_type')=='weibo':
                cid=t.get('containerid')
                if cid:
                    return cid
    except Exception:
        pass
    return '107603'+uid

def get_userInfo(id):
    url='https://m.weibo.cn/api/container/getIndex?type=uid&value='+id
    data=fetch(url)
    content=json.loads(data).get('data')
    description=content.get('userInfo').get('description')
    profile_url=content.get('userInfo').get('profile_url')
    verified=content.get('userInfo').get('verified')
    guanzhu=content.get('userInfo').get('follow_count')
    name=content.get('userInfo').get('screen_name')
    fensi=content.get('userInfo').get('followers_count')
    gender=content.get('userInfo').get('gender')
    urank=content.get('userInfo').get('urank')
    user_info = {
        "name": name,
        "profile_url": profile_url,
        "verified": verified,
        "description": description,
        "guanzhu": guanzhu,
        "fensi": fensi,
        "gender": gender,
        "urank": urank
    }
    return user_info
    # print("微博昵称："+name+"\n"+"微博主页地址："+profile_url+"\n"+"微博头像地址："+profile_image_url+"\n"+"是否认证："+str(verified)+"\n"+"微博说明："+description+"\n"+"关注人数："+str(guanzhu)+"\n"+"粉丝数："+str(fensi)+"\n"+"性别："+gender+"\n"+"微博等级："+str(urank)+"\n")


def get_weibo(id,file):
    global pic_num
    i=1
    weibo_count = 0  # 微博计数器
    while True:
        url='https://m.weibo.cn/api/container/getIndex?type=uid&value='+id
        weibo_url='https://m.weibo.cn/api/container/getIndex?type=uid&value='+id+'&containerid='+get_containerid(id)+'&page='+str(i)
        try:
            data=fetch(weibo_url)
            content=json.loads(data).get('data')
            cards=content.get('cards')
            if(len(cards)>0):
                for j in range(len(cards)):
                    if weibo_count > 10:
                        print('成功爬取10条微博,内容请见../spider_data/data')
                        return
                    print("-----正在爬取第"+str(i)+"页，第"+str(j)+"条微博------")
                    card_type=cards[j].get('card_type')
                    if(card_type==9):
                        mblog=cards[j].get('mblog')
                        attitudes_count=mblog.get('attitudes_count')
                        comments_count=mblog.get('comments_count')
                        created_at=mblog.get('created_at')
                        reposts_count=mblog.get('reposts_count')
                        scheme=cards[j].get('scheme')
                        text=mblog.get('text')

                        # 若为长文或包含“全文”链接，补抓长文正文
                        try:
                            is_long = bool(mblog.get('isLongText')) or ('/status/' in str(text))
                            mid = mblog.get('id') or mblog.get('mid')
                            if is_long and mid:
                                extend_url = 'https://m.weibo.cn/statuses/extend?id=' + str(mid)
                                ext_headers = {
                                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36',
                                    'Referer': 'https://m.weibo.cn/detail/' + str(mid)
                                }
                                if WEIBO_COOKIE:
                                    ext_headers['Cookie'] = WEIBO_COOKIE
                                    if 'XSRF-TOKEN' in WEIBO_COOKIE and 'x-xsrf-token' not in ext_headers:
                                        # 简单从 Cookie 中提取 XSRF-TOKEN 作为 header（非必须，但更稳）
                                        try:
                                            xs = [p for p in WEIBO_COOKIE.split(';') if 'XSRF-TOKEN' in p]
                                            if xs:
                                                ext_headers['x-xsrf-token'] = xs[0].split('=')[1].strip()
                                        except Exception:
                                            pass
                                proxies = None
                                if USE_PROXY and proxy_addr:
                                    proxies = {'http': 'http://'+proxy_addr, 'https': 'http://'+proxy_addr}
                                resp = requests.get(extend_url, headers=ext_headers, proxies=proxies, timeout=12)
                                if resp.ok:
                                    long_data = resp.json().get('data') or {}
                                    long_text = long_data.get('longTextContent')
                                    if long_text:
                                        text = long_text
                        except Exception:
                            pass

                        # 清理 HTML 为纯文本
                        try:
                            text = text.replace('<br />', '\n').replace('<br/>', '\n')
                            text = re.sub(r'<[^>]+>', '', text)
                            text = re.sub(r'\s+', ' ', text).strip()
                        except Exception:
                            pass
                        if mblog.get('pics') != None:
                            # print(mblog.get('original_pic'))
                            # print(mblog.get('pics'))
                            pic_archive = mblog.get('pics')
                            for _ in range(len(pic_archive)):
                                pic_num += 1
                                print(pic_archive[_]['large']['url'])
                                imgurl = pic_archive[_]['large']['url']
                                # 下载图片：请求头/可选Cookie/可选代理
                                img_headers = {
                                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36',
                                    'Referer': 'https://m.weibo.cn/'
                                }
                                if WEIBO_COOKIE:
                                    img_headers['Cookie'] = WEIBO_COOKIE
                                proxies = None
                                if USE_PROXY and proxy_addr:
                                    proxies = {'http': 'http://'+proxy_addr, 'https': 'http://'+proxy_addr}
                                img = requests.get(imgurl, headers=img_headers, proxies=proxies, timeout=15)
                                f = open(os.path.join(path, weibo_name, str(pic_num) + str(imgurl[-4:])), 'ab')  # 存储图片，多媒体文件需要参数b（二进制文件）
                                f.write(img.content)  # 多媒体存储content
                                f.close()

                        with open(file,'a',encoding='utf-8') as fh:
                            fh.write("----第"+str(i)+"页，第"+str(j)+"条微博----"+"\n")
                            fh.write("微博地址："+str(scheme)+"\n"+"发布时间："+str(created_at)+"\n"+"微博内容："+text+"\n"+"点赞数："+str(attitudes_count)+"\n"+"评论数："+str(comments_count)+"\n"+"转发数："+str(reposts_count)+"\n")
                            weibo_count += 1
                i+=1
                time.sleep(0.6)
            else:
                break
        except Exception as e:
            print(e)
            pass



if __name__ == "__main__":
    target_dir = os.path.join(path, weibo_name)
    if not os.path.isdir(target_dir):
        os.makedirs(target_dir, exist_ok=True)
    file = os.path.join(target_dir, weibo_name + ".txt")
    get_userInfo(id)
    get_weibo(id, file)