import requests
from lxml import etree
import json
import re
import os
import time
import hashlib
from urllib.parse import quote
import pymysql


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


URL= input("URL")


page = requests.get(f'{URL}', headers=headers, cookies=cookies, verify=False).text
title = re.findall(r'<title>(.*?)</title>', page)[0].split("_")[0]
print(title)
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
f'-c:v copy -c:a aac -map 0:v:0 -map 1:a:0 -shortest "act/{title}.mp4"')