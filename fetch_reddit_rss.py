import requests
import xml.etree.ElementTree as ET
import json
import os
import sys

import html
import re

def fetch_reddit_rss(subreddit):
    """利用未被封锁的 RSS 接口获取 Reddit 热门数据"""
    # 将原本的 .json 替换为 .rss
    url = f"https://www.reddit.com/r/{subreddit}/top.rss?t=day"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    print(f"正在通过 RSS 突围，抓取 r/{subreddit} 今日热门帖子...")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        # 如果这里还报 403，说明 Reddit 把 RSS 也封了，但目前它还是畅通的
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as err:
        print(f"网络请求错误: {err}")
        sys.exit(1)

def parse_and_save(xml_content, filename):
    """解析 RSS 并强行提取正文"""
    try:
        root = ET.fromstring(xml_content)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        clean_data = []
        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text
            link = entry.find('atom:link', ns).attrib['href']
            
            author_el = entry.find('atom:author/atom:name', ns)
            author = author_el.text if author_el is not None else "Unknown"
            
            # 核心新增逻辑：提取正文并清洗 HTML 标签
            content_el = entry.find('atom:content', ns)
            clean_text = ""
            if content_el is not None and content_el.text:
                # 1. 解码 HTML 实体 (比如把 &quot; 变成 ")
                raw_html = html.unescape(content_el.text)
                # 2. 用正则剔除所有 <...> 格式的 HTML 标签，只留纯文本
                clean_text = re.sub('<[^<]+>', '', raw_html).strip()
            
            clean_data.append({
                "title": title,
                "author": author,
                "content": clean_text, # 喂给 AI 的核心文字
                "url": link
            })
            
        output_path = os.path.join(os.path.dirname(__file__), filename)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(clean_data, f, ensure_ascii=False, indent=4)
            
        print(f"✅ 成功！带有正文的 WSB 数据已保存至: {output_path}")
        
    except Exception as e:
        print(f"解析失败: {e}")

if __name__ == "__main__":
    # 目标板块设定为 wallstreetbets
    TARGET_SUBREDDIT = "wallstreetbets" 
    
    # 获取数据并保存
    xml_data = fetch_reddit_rss(TARGET_SUBREDDIT)
    parse_and_save(xml_data, "wsb_daily_top.json")