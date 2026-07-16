# torsniff DHT 种子搜索服务
import logging
import requests
from src.config import TORSNIFF_API_URL


def _torsniff_get(path, params=None):
    try:
        url = f"{TORSNIFF_API_URL}{path}"
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logging.error(f"torsniff API 请求失败: {e}")
        raise


def search_torsniff(keyword):
    data = _torsniff_get("/api/search", {"q": keyword})
    return data.get("torrents", [])[:10]


def get_torsniff_latest(limit=10):
    data = _torsniff_get("/api/latest", {"limit": limit})
    return data.get("torrents", [])[:limit]


def get_torsniff_stats():
    return _torsniff_get("/api/stats")


def format_torrent_size(size_bytes):
    if size_bytes >= 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f}GB"
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.0f}MB"
    if size_bytes >= 1024:
        return f"{size_bytes / 1024:.0f}KB"
    return f"{size_bytes}B"
