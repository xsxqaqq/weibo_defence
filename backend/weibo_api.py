import time
import choose_quote
import requests

def comment(content, mid):
    headers = {
        "cookie": "SCF=AlqH84aj1W-RPOa92aGLl7hKb9DE7lBcmhqZgWECpXMnOpXDod1Go01muJOs-jakXl_8AJHPKpzwbE93FFHVlAI.; SUB=_2A25F1UQwDeRhGeFG6VsY8SfFzTyIHXVmq9n4rDV6PUJbktANLRTBkW1Nec1AgUPD0qrWuUg2sM_QeBVdVJXdtPHp; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5026s3FSvOGzyGwa4xqBvj5NHD95QN1hz41K241Kq7Ws4Dqcj.i--4iK.fiKLhi--ci-zfiKnpi--fi-2Xi-2Ni--Xi-iWi-iW; ALF=1761132896; MLOGIN=1; WEIBOCN_FROM=1110006030; _T_WM=82613313817; XSRF-TOKEN=ba6943; M_WEIBOCN_PARAMS=luicode%3D10000011%26lfid%3D231522type%253D1%2526t%253D10%2526q%253D%2523%25E7%258E%258B%25E8%2580%2585%25E8%258D%25A3%25E8%2580%2580%2523; mweibo_short_token=378e9e4b42",
        "x-xsrf-token": "ba6943",
        "referer": f"https://m.weibo.cn/detail/{mid}",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    }

    data = {
        "content": content,
        "mid": mid,
        "st": 'ba6943'
    }
    result = requests.post(url="https://m.weibo.cn/api/comments/create", headers=headers, data=data)
    print(result.content)



def send(content):
    headers = {
        "cookie": "SCF=AlqH84aj1W-RPOa92aGLl7hKb9DE7lBcmhqZgWECpXMnOpXDod1Go01muJOs-jakXl_8AJHPKpzwbE93FFHVlAI.; SUB=_2A25F1UQwDeRhGeFG6VsY8SfFzTyIHXVmq9n4rDV6PUJbktANLRTBkW1Nec1AgUPD0qrWuUg2sM_QeBVdVJXdtPHp; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5026s3FSvOGzyGwa4xqBvj5NHD95QN1hz41K241Kq7Ws4Dqcj.i--4iK.fiKLhi--ci-zfiKnpi--fi-2Xi-2Ni--Xi-iWi-iW; ALF=1761132896; MLOGIN=1; WEIBOCN_FROM=1110006030; _T_WM=82613313817; XSRF-TOKEN=ba6943; M_WEIBOCN_PARAMS=luicode%3D10000011%26lfid%3D231522type%253D1%2526t%253D10%2526q%253D%2523%25E7%258E%258B%25E8%2580%2585%25E8%258D%25A3%25E8%2580%2580%2523; mweibo_short_token=378e9e4b42",
        "x-xsrf-token": "ba6943",
        "referer": "https://m.weibo.cn/compose/",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    }

    data = {
        "content": content,
        "st": 'ba6943'
    }
    result = requests.post(url="https://m.weibo.cn/api/statuses/update", headers=headers, data=data)
    print(result.content)

#
# for i in range(0,5):
#     comment(choose_quote.choose_quote('quotes.txt'))
#     time.sleep(1)
