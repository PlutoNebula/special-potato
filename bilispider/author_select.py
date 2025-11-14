
from lxml import etree
import json
import re
import os
import time
import hashlib
from urllib.parse import quote
import pymysql
import bilibilispider as spi
import load 
n=0
password=input("请输入密码:").strip()
db_name=input("请输入数据库名:").strip()
load.password=password
load.db_name=db_name

db_config = {
    "host": "localhost",        
    "user": "root",            
    "password": f"{password}", 
    "database": f"{db_name}",        
    "charset": "utf8mb4",    
    "port": 3306,              
    "cursorclass": pymysql.cursors.DictCursor  
}
conn= pymysql.connect(
        host='localhost',
        user='root',
        password= f"{password}", 
        database= f"{db_name}",
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
cursor = conn.cursor()


author_id=input("请输入用户id:").strip() 


check_sql = """
    SELECT COUNT(*) AS table_exists 
    FROM information_schema.TABLES 
    WHERE TABLE_SCHEMA = %s  
        AND TABLE_NAME = %s   
"""

cursor.execute(check_sql, (db_config["database"], "ups"))
result = cursor.fetchone()
table_exists = result["table_exists"]  


if not table_exists:
    create_sql = """
        CREATE TABLE `ups` (
            id INT NOT NULL AUTO_INCREMENT,
    name TEXT,
    author_id TEXT,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    cursor.execute(create_sql)
    conn.commit()  
    print("ups表不存在，已成功创建")
else:
    print("ups表已存在，无需创建")




sql='''
select  author_id from ups;
'''
cursor.execute(sql)
list=cursor.fetchall()

for i in list:

    if i['author_id']==author_id:
        n=1
        name = "id_" + author_id
        author=spi.getname(author_id)
        name = "id_" + author_id
        sql = f"SELECT * from `{name}`"
        cursor.execute(sql)  
        list=cursor.fetchall()
        num=list[-1]["id"]
        print(num)
        print(spi.get_num(author_id))
        if num==spi.get_num(author_id):
            print("完成")
          
        else:
            nnn=0
            print("未完成")
            if nnn==0:
                try:
                    os.remove(f"act/{author}{num}.mp4")
                    print(f"删除act/{author}{num}.mp4")
                    sql = f"DELETE FROM {name} WHERE id={num};"
                    print(sql)
                    cursor.execute(sql)
                    conn.commit()
                    sql=f"ALTER TABLE {name} AUTO_INCREMENT = {num};"
                    cursor.execute(sql)
                    conn.commit()
                except FileNotFoundError:
                    pass
                nnn=1
                
            spi.main_spider(author_id,num)

        
      
        
        


if n==0:
    print("不存在")
    name = "id_" + author_id
    author=spi.getname(author_id)




    sql = "INSERT INTO `ups` (name,author_id)VALUES (%s, %s)"
    cursor.execute(sql, (author,author_id))
    conn.commit()

    sql = f"CREATE TABLE IF NOT EXISTS `{name}` (id int NOT NULL AUTO_INCREMENT,title varchar(255) NOT NULL,content text NOT NULL,author_id text DEFAULT NULL,author text DEFAULT NULL,length text DEFAULT NULL,video_review text DEFAULT NULL,play text DEFAULT NULL,address text DEFAULT NULL,PRIMARY KEY (id)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
   
   
   
   
    cursor.execute(sql)  

    spi.main_spider(author_id)