import requests
from lxml import etree
import json
import re
import os
import time
import hashlib
from urllib.parse import quote
import pymysql





_IDX = [46,47,18,2,53,8,23,32,15,50,10,31,58,3,45,35,27,43,5,49,33,9,42,19,29,28,14,39,12,38,41,13,37,48,7,16,24,55,40,61,26,17,0,1,60,51,30,4,22,25,54,21,56,59,6,63,57,62,11,36,20,34,44,52]

def build_mixin_key(img_url: str, sub_url: str) -> str:
    o = img_url.split("/")[-1].split(".")[0]
    a = sub_url.split("/")[-1].split(".")[0]
    s = o + a
    return ''.join(s[i] for i in _IDX)[:32]

def make_wbi_signed_params(params: dict, img_url: str, sub_url: str) -> dict:
  
    p = {k: v for k, v in params.items() if k != "w_rid"}

    p["wts"] = str(int(time.time()))
  
    pairs = []
    for k in sorted(p.keys()):
        v = p[k]
        if v is None:
            v = ""
        v = re.sub(r"[!'()*]", "", str(v))
        pairs.append(f"{quote(str(k), safe='-_.~')}={quote(str(v), safe='-_.~')}")
    m = "&".join(pairs)
    w_rid = hashlib.md5((m + build_mixin_key(img_url, sub_url)).encode("utf-8")).hexdigest()
    p["w_rid"] = w_rid
    return p










NAV_URL = 'https://api.bilibili.com/x/web-interface/nav'
ARC_URL = 'https://api.bilibili.com/x/space/wbi/arc/search'
NAVNUM_URL = "https://api.bilibili.com/x/space/navnum"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'sec-ch-ua-platform': '"Windows"',
    'sec-ch-ua': '"Not A(Brand";v="8", "Chromium";v="132", "Google Chrome";v="132"',
    'sec-ch-ua-mobile': '?0',
    'origin': 'https://www.bilibili.com',
    'sec-fetch-site': 'same-site',
    'sec-fetch-mode': 'cors',
    'sec-fetch-dest': 'empty',
    'referer': 'https://www.bilibili.com/video/BV1Vr1kBsEUv/?spm_id_from=333.1387.upload.video_card.click',
    'accept-language': 'zh-CN,zh;q=0.9',
    'priority': 'u=1, i',
}
cookies = {

    "buvid3": "0BC5B96C-9B4E-2AC9-383F-CEBC24A0A20F63122infoc",
    "b_nut": "1758629163",
    "_uuid": "7106FE225-610CA-5E52-DC86-833A77310C33B92439infoc",
    "buvid_fp": "0077629ff0a424a5df7cbb18a7bd44f4",
    "enable_web_push": "DISABLE",
    "buvid4": "58BB466D-EEB3-BBCB-00A4-924CD3B2928F64149-025092320-VkWh4qt86RTEkEoLHbR42w%3D%3D",
    "CURRENT_QUALITY": "0",
    "rpdid": "|(Jlklk|)|mm0J",
}

def get_num(author_id):
    VIDEO_SPACE = f'https://space.bilibili.com/{author_id}/upload/video'
    space_html = requests.get(VIDEO_SPACE, headers=headers, cookies=cookies, verify=False).text
    tree = etree.HTML(space_html)
    ee = tree.xpath("//meta[@name='spm_prefix']/@content")[0] 
    params = {}
    params["mid"]=author_id
    params["web_location"]=ee
    json=requests.get(NAVNUM_URL, headers=headers, cookies=cookies, verify=False,params=params,).json()
    num=json["data"]["video"]
    return num

    
def main_spider(author_id,num=1):
    from load import password,db_name
    conn= pymysql.connect(
        host='localhost',
        user='root',
        password= f"{password}", 
        database= f"{db_name}",
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()
    mmm=1
    numm=num
    VIDEO_SPACE = f'https://space.bilibili.com/{author_id}/upload/video'
    space_html = requests.get(VIDEO_SPACE, headers=headers, cookies=cookies, verify=False).text
   
    tree = etree.HTML(space_html)
    ee = tree.xpath("//meta[@name='spm_prefix']/@content")[0] 

    nav_resp = requests.get(NAV_URL, headers=headers, cookies=cookies, verify=False)
    nav_js = nav_resp.json()

    img_url = nav_js["data"]["wbi_img"]["img_url"]
    sub_url = nav_js["data"]["wbi_img"]["sub_url"]


    for i in range(1, 15):
    
        base_params = {
            "pn": str(i),
            "ps": "40",
            "tid": "0",
            "special_type": "",
            "order": "pubdate",
            "mid": f"{author_id}",
            "index": "0",
            "keyword": "",
            "order_avoided": "true",
            "platform": "web",
            "web_location": ee,              
            "dm_img_list": "[]",
            "dm_img_str": "V2ViR0wgMS4wIChPcGVuR0wgRVMgMi4wIENocm9taXVtKQ",
            "dm_cover_img_str": "QU5HTEUgKEludGVsLCBJbnRlbChSKSBHcmFwaGljcyAoMHgwMDAwN0Q2NykgRGlyZWN0M0QxMSB2c181XzAgcHNfNV8wLCBEM0QxMSlHb29nbGUgSW5jLiAoSW50ZW",
            "dm_img_inter": "{\"ds\":[],\"wh\":[2898,1006,26],\"of\":[128,256,128]}",
        }

        signed = make_wbi_signed_params(base_params, img_url, sub_url)
        r = requests.get(ARC_URL, headers=headers, cookies=cookies, params=signed, verify=False)





        js = r.json()
        
        vlist = js["data"]["list"]["vlist"]
        
        for v in vlist:
            if num<=get_num(author_id) and mmm>=numm:
                
                title = v["title"]
                author= v["author"]
                author_id= v["mid"]
                length= v["length"]
                video_review= v["video_review"]
                comment= v["comment"]
                play= v["play"]
                address= "c/act/%s%s.mp4 "%(author,num)
                sql = """
                INSERT INTO `id_%s` (title, content, author_id, author,length, video_review, play,address)
                VALUES (%s, %s, %s, %s, %s, %s, %s,%s)
                """
                cursor.execute(sql, (author_id,title, comment, author_id, author,length, video_review, play,address))
                conn.commit()

            
                bvid = v["bvid"]
                page = requests.get(f'https://www.bilibili.com/video/{bvid}', headers=headers, cookies=cookies, verify=False).text
        
                jn = re.findall(r'<script>window.__playinfo__=(.*?)</script>', page)[0]
                play = json.loads(jn)
                audio = play["data"]["dash"]["audio"][0]["baseUrl"]
                video = play["data"]["dash"]["video"][0]["baseUrl"]
                aud = requests.get(audio, headers=headers, cookies=cookies, verify=False)
                vid = requests.get(video, headers=headers, cookies=cookies, verify=False)
                with open("audio.m4a", "wb") as f:    
                    f.write(aud.content)
                with open("video.mp4", "wb") as f:
                    f.write(vid.content)
                os.system(
            f'ffmpeg -hide_banner -y -i "video.mp4" -i "audio.m4a" '
            f'-c:v copy -c:a aac -map 0:v:0 -map 1:a:0 -shortest "act/{author}{num}.mp4"'
        )
            name = "id_" + str(author_id)
      
            sql = f"SELECT * from `{name}`"
            cursor.execute(sql)  
            list=cursor.fetchall()
  
            num=list[-1]["id"]+1
            mmm+=1


def getname(author_id):
    author_id = int(author_id)
    VIDEO_SPACE = f'https://space.bilibili.com/{author_id}/upload/video'
    space_html = requests.get(VIDEO_SPACE, headers=headers, cookies=cookies, verify=False).text
    tree = etree.HTML(space_html)
    ee = tree.xpath("//meta[@name='spm_prefix']/@content")[0] 

    nav_resp = requests.get(NAV_URL, headers=headers, cookies=cookies, verify=False)
    nav_js = nav_resp.json()

    img_url = nav_js["data"]["wbi_img"]["img_url"]
    sub_url = nav_js["data"]["wbi_img"]["sub_url"]

    
    i=1
    
    base_params = {
        "pn": str(i),
        "ps": "40",
        "tid": "0",
        "special_type": "",
        "order": "pubdate",
        "mid": f"{author_id}",
        "index": "0",
        "keyword": "",
        "order_avoided": "true",
        "platform": "web",
        "web_location": ee,              
        "dm_img_list": "[]",
        "dm_img_str": "V2ViR0wgMS4wIChPcGVuR0wgRVMgMi4wIENocm9taXVtKQ",
        "dm_cover_img_str": "QU5HTEUgKEludGVsLCBJbnRlbChSKSBHcmFwaGljcyAoMHgwMDAwN0Q2NykgRGlyZWN0M0QxMSB2c181XzAgcHNfNV8wLCBEM0QxMSlHb29nbGUgSW5jLiAoSW50ZW",
        "dm_img_inter": "{\"ds\":[],\"wh\":[2898,1006,26],\"of\":[128,256,128]}",
    }

    signed = make_wbi_signed_params(base_params, img_url, sub_url)
    r = requests.get(ARC_URL, headers=headers, cookies=cookies, params=signed, verify=False)





    js = r.json()
 
    

    vlist = js["data"]["list"]["vlist"]
    name=vlist[0]["author"]

    return name

