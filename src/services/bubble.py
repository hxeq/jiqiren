# 冒泡系统：定时/热闹时自动插话，让机器人更真实

import time
import threading
import logging
import random
from urllib.parse import urljoin

_log = logging.getLogger(__name__)

DEFAULT_MIN_INTERVAL = 7200
DEFAULT_MAX_INTERVAL = 14400
DEFAULT_BURST_COUNT = 15
DEFAULT_BURST_WINDOW = 300
CHECK_INTERVAL = 60

BUBBLE_MIN_INTERVAL = DEFAULT_MIN_INTERVAL
BUBBLE_MAX_INTERVAL = DEFAULT_MAX_INTERVAL
BUBBLE_BURST_COUNT = DEFAULT_BURST_COUNT
BUBBLE_BURST_WINDOW = DEFAULT_BURST_WINDOW
ALLOWED_GROUP_ID = None

_state = {
    "last_bot_msg_time": 0,
    "last_bubble_time": 0,
    "msg_timestamps": [],
    "lock": threading.Lock(),
    "running": False,
}


def configure(min_interval=None, max_interval=None, burst_count=None, burst_window=None, group_id=None):
    global BUBBLE_MIN_INTERVAL, BUBBLE_MAX_INTERVAL, BUBBLE_BURST_COUNT, BUBBLE_BURST_WINDOW, ALLOWED_GROUP_ID
    if min_interval is not None:
        BUBBLE_MIN_INTERVAL = min_interval
    if max_interval is not None:
        BUBBLE_MAX_INTERVAL = max_interval
    if burst_count is not None:
        BUBBLE_BURST_COUNT = burst_count
    if burst_window is not None:
        BUBBLE_BURST_WINDOW = burst_window
    if group_id is not None:
        ALLOWED_GROUP_ID = group_id


def record_group_activity():
    with _state["lock"]:
        now = time.time()
        _state["msg_timestamps"].append(now)
        cutoff = now - BUBBLE_BURST_WINDOW
        _state["msg_timestamps"] = [t for t in _state["msg_timestamps"] if t > cutoff]


def record_bot_message():
    with _state["lock"]:
        _state["last_bot_msg_time"] = time.time()


def should_bubble():
    with _state["lock"]:
        now = time.time()

        recent = len(_state["msg_timestamps"])
        if recent >= BUBBLE_BURST_COUNT:
            if now - _state["last_bubble_time"] > 600:
                _state["last_bubble_time"] = now
                return "burst"

        if _state["last_bot_msg_time"] > 0:
            target = random.randint(BUBBLE_MIN_INTERVAL, BUBBLE_MAX_INTERVAL)
            if now - _state["last_bot_msg_time"] > target:
                if now - _state["last_bubble_time"] > 3600:
                    _state["last_bubble_time"] = now
                    return "idle"

        return None


def generate_bubble_message(bubble_type):
    import requests
    from src.config import DEEPSEEK_API_KEY, DEEPSEEK_API_BASE, DEEPSEEK_MODEL

    if not DEEPSEEK_API_KEY:
        return None

    hour = time.localtime().tm_hour
    time_desc_map = {
        0: "深夜", 1: "深夜", 2: "凌晨", 3: "凌晨", 4: "凌晨",
        5: "清晨", 6: "早上", 7: "早上", 8: "上午", 9: "上午",
        10: "上午", 11: "中午", 12: "中午", 13: "下午", 14: "下午",
        15: "下午", 16: "傍晚", 17: "傍晚", 18: "晚上", 19: "晚上",
        20: "晚上", 21: "深夜", 22: "深夜", 23: "深夜",
    }
    time_desc = time_desc_map.get(hour, "")

    if bubble_type == "burst":
        from src.services.memory import get_recent_group_messages
        msg_lines = get_recent_group_messages(ALLOWED_GROUP_ID, minutes=10, limit=15)
        if not msg_lines:
            return None
        recent_text = "\n".join(msg_lines)
        system = "你是一个群聊成员。群里聊得正热闹。请用简短的一句话（20字以内）自然地参与聊天，像一个普通群友。不要说自己是机器人。"
        user_prompt = f"最近群聊消息：\n{recent_text}\n\n请用一句话插话："
    else:
        system = f"你是一个群聊成员。现在是{time_desc}。请用简短的一句话（20字以内）自然地活跃气氛。不要说自己是机器人，不要用'冒泡'这个词。"
        user_prompt = "群里安静了一段时间了，请说一句话活跃气氛："

    resource = "v1/chat/completions" if "deepseek" in DEEPSEEK_API_BASE else "chat/completions"
    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(
            urljoin(DEEPSEEK_API_BASE, resource),
            json=payload, headers=headers, timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        text = (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
        if text:
            _log.info(f"冒泡消息: {text}")
        return text or None
    except Exception as e:
        _log.error(f"生成冒泡消息失败: {e}")
        return None


def _bubble_loop():
    from src.services.onebot_api import send_group_message

    _log.info("冒泡系统已启动")
    while _state.get("running"):
        time.sleep(CHECK_INTERVAL)
        if not ALLOWED_GROUP_ID:
            continue
        bubble_type = should_bubble()
        if not bubble_type:
            continue
        _log.info(f"触发冒泡: {bubble_type}")
        msg = generate_bubble_message(bubble_type)
        if msg:
            send_group_message(ALLOWED_GROUP_ID, msg)
            record_bot_message()


def start():
    if _state.get("running"):
        return
    _state["running"] = True
    _state["last_bot_msg_time"] = time.time()
    t = threading.Thread(target=_bubble_loop, daemon=True)
    t.start()


def stop():
    _state["running"] = False
