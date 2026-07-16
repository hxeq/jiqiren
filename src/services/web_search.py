# Web Search 服务
import re
import html
import time
import logging
import requests
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET
from src.config import (
    WEB_SEARCH_MAX_RESULTS, WEB_SEARCH_TIMEOUT, WEB_SEARCH_RETRIES,
    WEB_SEARCH_BING_HOST, DEEP_RESEARCH_MAX_PAGES, DEEP_RESEARCH_MAX_CHARS,
)


def http_get_with_retries(url, headers, timeout, retries):
    last_err = None
    for _ in range(max(1, retries + 1)):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
            return resp
        except Exception as e:
            last_err = e
            time.sleep(0.6)
    raise last_err


def web_search_duckduckgo(query, max_results):
    q = (query or "").strip()
    if not q:
        return []
    url = f"https://duckduckgo.com/html/?q={quote_plus(q)}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36",
    }
    try:
        resp = http_get_with_retries(url, headers=headers, timeout=WEB_SEARCH_TIMEOUT, retries=WEB_SEARCH_RETRIES)
        page = resp.text
    except Exception as e:
        logging.error(f"联网搜索失败: {e}")
        return []

    def strip_tags(s):
        return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

    titles = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page, re.S)
    snippets = re.findall(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', page, re.S)
    results = []
    for idx, (href, title_html) in enumerate(titles[:max_results]):
        snippet_html = snippets[idx] if idx < len(snippets) else ""
        results.append({"title": strip_tags(title_html), "url": strip_tags(href), "snippet": strip_tags(snippet_html)})
    return results


def web_search_bing_rss(query, max_results):
    q = (query or "").strip()
    if not q:
        return []
    url = f"https://{WEB_SEARCH_BING_HOST}/search?q={quote_plus(q)}&format=rss"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36",
    }
    try:
        resp = http_get_with_retries(url, headers=headers, timeout=WEB_SEARCH_TIMEOUT, retries=WEB_SEARCH_RETRIES)
        xml_text = resp.text
    except Exception as e:
        logging.error(f"联网搜索失败(bing): {e}")
        return []

    try:
        root = ET.fromstring(xml_text)
    except Exception as e:
        logging.error(f"解析搜索结果失败(bing): {e}")
        return []

    def strip_tags(s):
        return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

    results = []
    for item in root.findall(".//item"):
        title = strip_tags(item.findtext("title") or "")
        link = strip_tags(item.findtext("link") or "")
        desc = strip_tags(item.findtext("description") or "")
        if not title and not link:
            continue
        results.append({"title": title, "url": link, "snippet": desc})
        if len(results) >= max_results:
            break
    return results


def web_search(query, max_results=None):
    if max_results is None:
        max_results = WEB_SEARCH_MAX_RESULTS
    results = web_search_bing_rss(query, max_results)
    if results:
        return results
    return web_search_duckduckgo(query, max_results)


def fetch_webpage_text(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36",
    }
    try:
        resp = http_get_with_retries(url, headers=headers, timeout=WEB_SEARCH_TIMEOUT, retries=WEB_SEARCH_RETRIES)
        content_type = (resp.headers.get("content-type") or "").lower()
        if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
            return ""
        page = resp.text
    except Exception as e:
        logging.error(f"抓取网页失败: {url} | {e}")
        return ""

    page = re.sub(r"(?is)<script\b.*?</script>", " ", page)
    page = re.sub(r"(?is)<style\b.*?</style>", " ", page)
    page = re.sub(r"(?is)<noscript\b.*?</noscript>", " ", page)
    page = re.sub(r"(?is)<[^>]+>", " ", page)
    page = html.unescape(page)
    page = re.sub(r"\s+", " ", page).strip()
    return page[:DEEP_RESEARCH_MAX_CHARS]


def deep_research_pages(web_results):
    pages = []
    for item in (web_results or [])[:DEEP_RESEARCH_MAX_PAGES]:
        url = (item.get("url") or "").strip()
        if not url:
            continue
        text = fetch_webpage_text(url)
        if not text:
            continue
        pages.append({"title": item.get("title") or "", "url": url, "content": text})
    return pages
