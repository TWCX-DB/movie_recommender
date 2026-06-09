import requests
import json
import time
import random
# import bs4

iplist = []

with open('ipdaili.txt') as f:
    iplist = f.readlines()

def getip():
    proxy = iplist[random.randint(0,len(iplist)-1)]
    proxy = proxy.replace('\n','')
    proxies = {
        'http': 'http://' + str(proxy),
    }
    return proxies

headers = [
    {
        'User-Agent': "Mozilla/5.0 (X11; U; Linux x86_64; zh-CN; rv:1.9.2.10) Gecko/20100922 Ubuntu/10.10 (maverick) Firefox/3.6.10"
    },
    {
        'User-Agent': "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36 OPR/26.0.1656.60"
    },
    {
        'User-Agent': "Mozilla/5.0 (compatible; MSIE 9.0; Windows NT 6.1; WOW64; Trident/5.0; SLCC2; .NET CLR 2.0.50727; .NET CLR 3.5.30729; .NET CLR 3.0.30729; Media Center PC 6.0; .NET4.0C; .NET4.0E; QQBrowser/7.0.3698.400)"
    },
    {
        'User-Agent': "Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/4.0; SV1; QQDownload 732; .NET4.0C; .NET4.0E; SE 2.X MetaSr 1.0)"
    },
    {
        'User-Agent': "Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko"
    },
    {
        'User-Agent': "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Maxthon/4.4.3.4000 Chrome/30.0.1599.101 Safari/537.36"
    }
]

for i in range(12, 100, 1):
    time.sleep(2)
    r = requests.get('https://movie.douban.com/j/chart/top_list?type=11&interval_id=50:40&action=&start=' + str(
        i * 20) + '&limit=20', proxies=getip(),
                     headers=random.choice(headers))
    result = json.loads(r.text)
    with open("ur.txt", 'a', encoding='utf-8') as f:
        f.write(str(result) + '\n')