# 接收信息层 (Input Layer)
# 消息接收 / 过滤 / 预处理 / 图像提取

import re
import logging
from src.services.onebot_api import fetch_message_by_id


def extract_prompt_text(event):
    """提取@机器人后的纯文本"""
    msg = event.get("message")
    if isinstance(msg, list):
        parts = []
        for seg in msg:
            if not isinstance(seg, dict):
                continue
            if seg.get("type") == "text":
                text = (seg.get("data") or {}).get("text")
                if text:
                    parts.append(text)
        return "".join(parts).strip()

    text = extract_message_text(event)
    from src.config import BOT_SELF_ID
    self_id = BOT_SELF_ID if BOT_SELF_ID is not None else event.get("self_id")
    if self_id:
        text = text.replace(f"[CQ:at,qq={self_id}]", "")
    text = re.sub(r"\[CQ:at,qq=\d+\]", "", text)
    return text.strip()


def extract_message_text(event):
    raw = event.get("raw_message")
    if isinstance(raw, str) and raw:
        return raw
    msg = event.get("message")
    if isinstance(msg, str):
        return msg
    if isinstance(msg, list):
        parts = []
        for seg in msg:
            if not isinstance(seg, dict):
                continue
            if seg.get("type") == "text":
                text = (seg.get("data") or {}).get("text")
                if text:
                    parts.append(text)
            else:
                parts.append(f"[{seg.get('type')}]")
        return "".join(parts).strip()
    return ""


def is_at_self(event):
    """检测是否 @了机器人"""
    from src.config import BOT_SELF_ID
    self_id = BOT_SELF_ID
    if self_id is None:
        self_id = event.get("self_id")
    if not self_id:
        return False

    msg = event.get("message")
    if isinstance(msg, list):
        for seg in msg:
            if not isinstance(seg, dict):
                continue
            if seg.get("type") != "at":
                continue
            qq = (seg.get("data") or {}).get("qq")
            if qq is None:
                continue
            try:
                if int(qq) == int(self_id):
                    return True
            except Exception:
                if str(qq) == str(self_id):
                    return True

    raw = event.get("raw_message")
    if isinstance(raw, str):
        if f"[CQ:at,qq={self_id}]" in raw:
            return True
    return False


def extract_images_from_event(event):
    """从当前消息中提取图片URL"""
    msg = event.get("message")
    if not isinstance(msg, list):
        return []
    urls = []
    for seg in msg:
        if not isinstance(seg, dict):
            continue
        if seg.get("type") != "image":
            continue
        url = (seg.get("data") or {}).get("url")
        if url:
            urls.append(str(url))
    return urls


def extract_images_from_reply(event):
    """从引用的回复消息中提取图片URL"""
    msg = event.get("message")
    if not isinstance(msg, list):
        return [], None
    for seg in msg:
        if not isinstance(seg, dict):
            continue
        if seg.get("type") != "reply":
            continue
        reply_id = (seg.get("data") or {}).get("id")
        if not reply_id:
            continue
        quoted_msg = fetch_message_by_id(reply_id)
        if not quoted_msg:
            return [], None
        sender_nick = (quoted_msg.get("sender") or {}).get("nickname")
        quoted_msg_body = quoted_msg.get("message")
        if not isinstance(quoted_msg_body, list):
            return [], None
        urls = []
        for s in quoted_msg_body:
            if not isinstance(s, dict):
                continue
            if s.get("type") != "image":
                continue
            url = (s.get("data") or {}).get("url")
            if url:
                urls.append(str(url))
        return urls, sender_nick
    return [], None


def get_at_users(event):
    """获取消息中@的其他用户ID列表（排除机器人自身）"""
    from src.config import BOT_SELF_ID
    self_id = BOT_SELF_ID or event.get("self_id")
    msg = event.get("message")
    if not isinstance(msg, list):
        return []
    at_users = []
    for seg in msg:
        if not isinstance(seg, dict):
            continue
        if seg.get("type") != "at":
            continue
        qq = (seg.get("data") or {}).get("qq")
        if qq is None:
            continue
        try:
            qq = int(qq)
        except Exception:
            continue
        if self_id and qq == int(self_id):
            continue
        at_users.append(qq)
    return at_users


def get_all_images(event):
    """获取消息中的所有图片（当前消息 + 引用消息）"""
    images = extract_images_from_event(event)
    reply_sender = None
    if not images:
        reply_images, reply_sender = extract_images_from_reply(event)
        images = reply_images or []
    return images, reply_sender
