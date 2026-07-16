# JavBus 番号查询服务
import re
import time
import logging
import requests
from src.config import JAVBUS_ENABLED, JAVBUS_BASE_URL, JAVDB_BASE_URL, _http_proxy

_javbus_session = None


def _javbus_bypass_age():
    global _javbus_session
    if _javbus_session is None:
        _javbus_session = requests.Session()
        _javbus_session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })
        proxies = {"http": _http_proxy, "https": _http_proxy} if _http_proxy else None
        if proxies:
            _javbus_session.proxies.update(proxies)


def _javbus_get(url, referer=None, retry=2):
    _javbus_bypass_age()
    headers = {}
    if referer:
        headers["Referer"] = referer

    for attempt in range(retry + 1):
        try:
            resp = _javbus_session.get(url, headers=headers, timeout=15)
            if "driver-verify" in resp.url:
                verify_url = resp.url
                _javbus_session.post(verify_url, data={"Submit": "確認"}, headers={
                    "Referer": verify_url,
                    "Origin": "https://www.javbus.com",
                }, timeout=15)
                resp = _javbus_session.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            if attempt < retry:
                logging.warning(f"JavBus请求重试 {attempt+1}/{retry}: {e}")
                time.sleep(1)
                continue
            raise


def _javbus_parse_detail(html_text, code):
    info = {}
    m = re.search(r"<h3>([^<]+)</h3>", html_text)
    if m:
        title = m.group(1).strip()
        if title.upper().startswith(code.upper()):
            title = title[len(code):].strip()
        info["title"] = title
    m = re.search(r'發行日期:</span>\s*(\d{4}-\d{2}-\d{2})', html_text)
    if m:
        info["date"] = m.group(1)
    m = re.search(r'長度:</span>\s*(\d+分鐘)', html_text)
    if m:
        info["duration"] = m.group(1)
    m = re.search(r'導演:</span>\s*<a[^>]*>([^<]+)</a>', html_text)
    if m:
        info["director"] = m.group(1).strip()
    m = re.search(r'製作商:</span>\s*<a[^>]*>([^<]+)</a>', html_text)
    if m:
        info["maker"] = m.group(1).strip()
    m = re.search(r'發行商:</span>\s*<a[^>]*>([^<]+)</a>', html_text)
    if m:
        info["publisher"] = m.group(1).strip()
    m = re.search(r'系列:</span>\s*<a[^>]*>([^<]+)</a>', html_text)
    if m:
        info["series"] = m.group(1).strip()
    tag_section = re.search(r'類別:.*?</p>', html_text, re.DOTALL)
    if tag_section:
        tags = []
        for m in re.finditer(r'<a\s+href="[^"]*genre[^"]*"[^>]*>\s*([^<]+)\s*</a>', tag_section.group(0)):
            tags.append(m.group(1).strip())
        info["tags"] = tags
    star_section = re.search(r'演員:.*?(?:</p>|</ul>)', html_text, re.DOTALL)
    if star_section:
        actresses = []
        for m in re.finditer(r'star-name[^>]*>\s*<a[^>]*>([^<]+)</a>', star_section.group(0)):
            actresses.append(m.group(1).strip())
        if not actresses:
            for m in re.finditer(r'<a\s+href="[^"]*star[^"]*"[^>]*title="([^"]+)"', star_section.group(0)):
                actresses.append(m.group(1).strip())
        info["actresses"] = actresses
    m = re.search(r"var img = '([^']+)'", html_text)
    if m:
        cover_path = m.group(1)
        info["cover"] = f"https://www.javbus.com{cover_path}" if cover_path.startswith("/") else cover_path
    if "cover" not in info:
        m = re.search(r'<a\s+class="bigImage"[^>]*href="([^"]+)"', html_text)
        if m:
            info["cover"] = m.group(1)
    m = re.search(r"var gid = (\d+)", html_text)
    if m:
        info["gid"] = m.group(1)
    m = re.search(r"var uc = (\d+)", html_text)
    if m:
        info["uc"] = m.group(1)
    info["code"] = code.upper()
    info["detailUrl"] = f"https://www.javbus.com/{code}"
    return info


def _javbus_parse_search(html_text):
    results = []
    for block_m in re.finditer(r'<a\s+[^>]*class="movie-box"[^>]*>.*?</a>', html_text, re.DOTALL):
        block = block_m.group(0)
        title_m = re.search(r'title="([^"]*)"', block)
        href_m = re.search(r'href="(?:https?://[^/]+)?/([^"]+)"', block)
        if title_m and href_m:
            title = title_m.group(1).strip()
            code = href_m.group(1).upper()
            results.append({"code": code, "title": title, "url": f"/{code}"})
    if not results:
        for m in re.finditer(r"<date>([A-Za-z]{2,6}-\d{2,5})</date>", html_text):
            code = m.group(1).upper()
            results.append({"code": code, "title": "", "url": f"/{code}"})
    seen = set()
    unique = []
    for r in results:
        if r["code"] not in seen:
            seen.add(r["code"])
            unique.append(r)
    return unique[:10]


def search_javbus(query):
    if not JAVBUS_ENABLED:
        raise RuntimeError("JavBus 搜索未启用")
    html_text = _javbus_get(
        f"{JAVBUS_BASE_URL}/search/{query}&type=&parent=ce",
        referer=f"{JAVBUS_BASE_URL}/",
    )
    m = re.search(r"<h3>([^<]+)</h3>", html_text)
    if m and any(kw in m.group(1) for kw in (query.upper(), "識別碼")):
        return _javbus_parse_search(html_text)
    if 'class="movie-box"' in html_text:
        return _javbus_parse_search(html_text)
    return _javbus_parse_search(html_text)


def fetch_javbus_magnets(code, gid, img_path, uc="0"):
    """通过 AJAX 获取磁力链接"""
    import random
    referer = f"{JAVBUS_BASE_URL}/{code}"
    floor = random.randint(1, 1000)
    img = img_path.replace("https://www.javbus.com", "") if img_path.startswith("http") else img_path
    ajax_url = f"{JAVBUS_BASE_URL}/ajax/uncledatoolsbyajax.php?gid={gid}&lang=zh&img={img}&uc={uc}&floor={floor}"
    html_text = _javbus_get(ajax_url, referer=referer)
    magnets = []
    for m in re.finditer(
        r'href="(magnet:\?xt=urn:btih:[^"]+)"[^>]*>\s*(?:<!\[CDATA\[)?([^<\]]+)',
        html_text, re.DOTALL,
    ):
        name = m.group(2).strip()
        magnets.append({"link": m.group(1), "name": name})
    for m in re.finditer(r"<td[^>]*>\s*([\d.]+GB|[\d.]+MB|[\d.]+KB)\s*</td>", html_text):
        idx = len([x for x in magnets if "size" in x])
        if idx < len(magnets) and "size" not in magnets[idx]:
            magnets[idx]["size"] = m.group(1)
    return magnets


def search_javbus_star(name):
    """搜索艺人，返回 (star_id, star_name) 或 None"""
    html_text = _javbus_get(
        f"{JAVBUS_BASE_URL}/searchstar/{name}",
        referer=f"{JAVBUS_BASE_URL}/",
    )
    for m in re.finditer(
        r'<a\s+class="avatar-box[^"]*"\s+href="https?://[^/]+/star/([a-z0-9]+)"',
        html_text,
    ):
        sid = m.group(1)
        block = html_text[m.start():m.start() + 500]
        sname = ""
        nm = re.search(r'<img[^>]+title="([^"]+)"', block)
        if nm:
            sname = nm.group(1).strip()
        if not sname:
            nm = re.search(r'<span[^>]*>([^<]+)', block)
            if nm:
                sname = nm.group(1).strip()
        return sid, sname
    return None, None


def fetch_star_movies(star_id, page=1):
    """获取艺人影片列表，返回 (star_name, movies, has_next_page)"""
    url = f"{JAVBUS_BASE_URL}/star/{star_id}"
    if page > 1:
        url += f"/{page}"
    html_text = _javbus_get(url, referer=f"{JAVBUS_BASE_URL}/")
    
    star_name = ""
    m = re.search(r"<b>([^<]+)\s*-\s*女優", html_text)
    if m:
        star_name = m.group(1).strip()
    
    movies = []
    for m in re.finditer(
        r'<a class="movie-box" href="https?://[^/]+/([^"]+)".*?'
        r'<img src="[^"]*" title="([^"]+)".*?'
        r'<date>([^<]+)</date>',
        html_text, re.DOTALL,
    ):
        code = m.group(1)
        title = m.group(2).strip()
        date = m.group(3).strip()
        movies.append({"code": code, "title": title, "date": date})
    
    has_next = bool(re.search(rf'href="/star/{re.escape(star_id)}/{page+1}"', html_text))
    
    return star_name or "", movies, has_next


def fetch_javbus_detail(code):
    if not JAVBUS_ENABLED:
        raise RuntimeError("JavBus 搜索未启用")
    html_text = _javbus_get(f"{JAVBUS_BASE_URL}/{code}", referer=f"{JAVBUS_BASE_URL}/")
    return _javbus_parse_detail(html_text, code)


# --- JavDB 艺人搜索 ---

def _javdb_get(url, retry=2):
    _javbus_bypass_age()
    for attempt in range(retry + 1):
        try:
            resp = _javbus_session.get(url, timeout=15)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            if attempt < retry:
                logging.warning(f"JavDB请求重试 {attempt+1}/{retry}: {e}")
                time.sleep(1)
                continue
            raise


def search_javbus_star(name):
    """搜索艺人 → 返回 (actor_id, actor_name) 从 JavDB"""
    from urllib.parse import quote
    html_text = _javdb_get(f"{JAVDB_BASE_URL}/search?q={quote(name)}&f=actor")

    # 从演员搜索结果中提取第一个匹配的演员
    for m in re.finditer(r'href="/actors/([^"]+)"', html_text):
        actor_id = m.group(1).strip()
        # 提取演员名称（链接附近的文本）
        block = html_text[m.start():m.start() + 300]
        name_m = re.search(r'(?:title|alt)="([^"]+)"', block)
        if not name_m:
            name_m = re.search(r'<span[^>]*>([^<]+)</span>', block)
        if not name_m:
            name_m = re.search(r'<strong[^>]*>([^<]+)</strong>', block)
        sname = name_m.group(1).strip() if name_m else actor_id
        return actor_id, sname

    # 回退：从 all 搜索中找演员链接
    html_text = _javdb_get(f"{JAVDB_BASE_URL}/search?q={quote(name)}&f=all")
    for m in re.finditer(r'href="/actors/([^"]+)"[^>]*>\s*(?:<[^>]*>)*\s*([\u4e00-\u9fff\w\s]+?)\s*(?:<|$)', html_text):
        actor_id = m.group(1).strip()
        sname = m.group(2).strip() if m.group(2) else actor_id
        if sname and len(sname) < 30:
            return actor_id, sname

    return None, None


def fetch_star_movies(actor_id, page=1):
    """获取艺人影片列表 → 从 JavDB"""
    url = f"{JAVDB_BASE_URL}/actors/{actor_id}"
    if page > 1:
        url += f"?page={page}"
    html_text = _javdb_get(url)

    star_name = ""
    m = re.search(r'<title>([^<]*)</title>', html_text)
    if m:
        star_name = m.group(1).strip().replace(" | JavDB", "")

    movies = []

    # 匹配 JavDB 影片卡片：box 链接 + uid + title + date
    movie_blocks = re.finditer(
        r'<a\s+class="[^"]*box[^"]*"\s+href="/v/([^"]+)"[^>]*>(.*?)</a>\s*(?:</div>)?\s*'
        r'(?:<div[^>]*>)?\s*(?:<a[^>]*href="/v/[^"]*"[^>]*>)?\s*'
        r'(?:<div[^>]*class="[^"]*video-title[^"]*"[^>]*>\s*<strong[^>]*>([^<]+)</strong>',
        html_text, re.DOTALL,
    )

    for m in movie_blocks:
        code_hash = m.group(1)
        block = m.group(2)
        title = m.group(3).strip() if m.group(3) else ""

        # 从 block 中提取 uid（番号）
        uid_m = re.search(r'class="[^"]*uid[^"]*"[^>]*>([^<]+)<', block)
        code = uid_m.group(1).strip() if uid_m else code_hash

        # 从 block 中提取日期
        date_m = re.search(r'class="[^"]*date[^"]*"[^>]*>([^<]+)<', block)
        date = date_m.group(1).strip() if date_m else ""

        movies.append({"code": code, "title": title, "date": date})

    # 备选：更宽松的匹配
    if not movies:
        codes = re.findall(r'class="[^"]*uid[^"]*"[^>]*>([^<]+)<', html_text)
        titles = [t.strip() for t in re.findall(r'<strong[^>]*class="[^"]*title[^"]*"[^>]*>(.*?)</strong>', html_text, re.DOTALL)]
        if not titles:
            titles = [t.strip() for t in re.findall(r'class="[^"]*video-title[^"]*"[^>]*>\s*<strong[^>]*>(.*?)</strong>', html_text, re.DOTALL)]
        dates = [d.strip() for d in re.findall(r'class="[^"]*date[^"]*"[^>]*>([^<]+)<', html_text)]
        for i, code in enumerate(codes):
            movies.append({
                "code": code,
                "title": titles[i] if i < len(titles) else "",
                "date": dates[i] if i < len(dates) else "",
            })

    has_next = bool(re.search(rf'/actors/{re.escape(actor_id)}\?page={page+1}', html_text))

    return star_name, movies, has_next
