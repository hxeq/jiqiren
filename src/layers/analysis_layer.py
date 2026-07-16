# 分析信息层 (Analysis Layer)
# 意图识别 / 命令路由

import re
import time
from src.config import ENABLE_WEB_SEARCH, DEEP_RESEARCH_MODEL


def parse_search_request(text):
    """解析搜索/深度搜索请求"""
    t = (text or "").strip()
    for prefix in ("深度搜索 ", "深度查询 ", "深度研究 ", "研究一下 ", "/ds "):
        if t.startswith(prefix):
            q = t[len(prefix):].strip()
            return ("deep", q or None)
    for prefix in ("/s ", "搜索 ", "查询 ", "联网 ", "查 "):
        if t.startswith(prefix):
            q = t[len(prefix):].strip()
            return ("search", q or None)
    return (None, None)


def is_time_query(text):
    """检查是否是时间查询"""
    keywords = ["当前时间", "现在时间", "现在几点", "几点了", "北京时间"]
    t = (text or "").strip()
    for k in keywords:
        if k in t:
            return True
    return False


class IntentRouter:
    """意图路由 - 根据用户消息决定调用哪个功能"""

    COMMAND_PATTERNS = [
        ("help",               r"^(帮助|命令|功能|菜单|help|使用说明)$"),
        ("profile_clear",      r"^(清空画像|重置画像)$"),
        ("profile_query",      r"^(画像|我的画像|画像信息)$"),
        ("voice_list",         r"^(语音列表|声色列表)\s*$"),
        ("voice_send",         r"^说话\s+(\S+)\s+(.+)" ),
        ("download",           r"^下载\s+(\S+)\s*$"),
        ("jm_search",          r"^搜漫画\s+(.+?)\s*$"),
        ("jm_info",            r"^查本子\s+(\S+)\s*$"),
        ("torrent_search",     r"^搜种(?:子)?\s+(.+?)\s*$"),
        ("torrent_latest",     r"^最新种(?:子)?\s*$"),
        ("torrent_stats",      r"^种子统计\s*$"),
        ("javbus_search",      r"^搜番(?:号)?\s+(.+?)\s*$"),
        ("javbus_detail",      r"^查番(?:号)?\s+([A-Za-z]{2,6}[-_]?\d{2,5})\s*(图片)?"),
        ("javbus_actress",     r"^查艺人\s+(.+?)(?:\s+(\d+))?\s*$"),
    ]

    def __init__(self, message, has_images, at_users=None):
        self.message = message
        self.has_images = has_images
        self.at_users = at_users or []

    def route(self):
        """返回 (intent, match) 或 (None, None)"""

        # 1. 精确匹配命令
        for intent, pattern in self.COMMAND_PATTERNS:
            m = re.match(pattern, self.message)
            if m:
                return (intent, m)

        # 2. Web 搜索
        if ENABLE_WEB_SEARCH:
            search_mode, web_query = parse_search_request(self.message)
            if web_query:
                if is_time_query(web_query):
                    return ("time", web_query)
                if search_mode == "deep":
                    return ("deep_search", web_query)
                return ("web_search", web_query)

        # 3. @用户点评
        if self.at_users:
            target_uid = self.at_users[0]
            if not self.message or self.message.startswith("点评"):
                return ("review", target_uid)

        # 4. 兜底：AI 对话
        return ("chat", None)
