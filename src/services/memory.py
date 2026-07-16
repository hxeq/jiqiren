# 用户记忆/画像服务
import re
import html
import time
import sqlite3
from pathlib import Path
import logging
from src.config import ENABLE_MEMORY, MEMORY_DB_PATH, PROFILE_TOP_TERMS, DEEPSEEK_API_KEY, DEEPSEEK_MODEL, DEEPSEEK_API_BASE
from urllib.parse import urljoin


def init_memory_db():
    if not ENABLE_MEMORY:
        return
    db_path = Path(MEMORY_DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            ts INTEGER NOT NULL, message_id INTEGER, raw_message TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS user_stats (
            user_id INTEGER PRIMARY KEY, msg_count INTEGER NOT NULL DEFAULT 0,
            last_ts INTEGER, last_group_id INTEGER, last_message TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS user_terms (
            user_id INTEGER NOT NULL, term TEXT NOT NULL,
            cnt INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (user_id, term))""")


def tokenize_terms(text):
    t = (text or "").strip()
    if not t:
        return []
    t = html.unescape(t)
    t = re.sub(r"\[CQ:[^\]]+\]", " ", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    stopwords = {"cq", "qq", "at", "amp", "name", "http", "https", "www"}
    command_words = {"画像", "清空", "重置", "帮助", "命令", "功能", "菜单", "语音", "声色",
                     "说话", "下载", "漫画", "本子", "种子", "最新", "统计", "番号",
                     "艺人", "列表", "使用说明", "点评"}
    tokens = re.findall(r"[\u4e00-\u9fff]{2,}|[A-Za-z0-9_]{2,}", t)
    out = []
    for tok in tokens:
        s = tok.lower()
        if s in stopwords or s in command_words:
            continue
        if re.fullmatch(r"\d{6,}", s):
            continue
        if re.fullmatch(r"[0-9a-f]{12,}", s):
            continue
        if re.fullmatch(r"\d+", s):
            continue
        if re.fullmatch(r"[a-z_]{1,2}", s):
            continue
        out.append(s)
    return out


def extract_plain_text_for_memory(event):
    msg = event.get("message")
    if isinstance(msg, list):
        parts = []
        for seg in msg:
            if not isinstance(seg, dict):
                continue
            if seg.get("type") != "text":
                continue
            text = (seg.get("data") or {}).get("text")
            if text:
                parts.append(text)
        return "".join(parts).strip()
    raw = event.get("raw_message")
    if not isinstance(raw, str):
        raw = ""
    raw = html.unescape(raw)
    raw = re.sub(r"\[CQ:[^\]]+\]", " ", raw, flags=re.I)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def memory_record_group_message(event):
    if not ENABLE_MEMORY:
        return
    group_id = event.get("group_id")
    user_id = event.get("user_id")
    if not isinstance(group_id, int) or not isinstance(user_id, int):
        return
    ts = event.get("time")
    if not isinstance(ts, int):
        ts = int(time.time())
    message_id = event.get("message_id")
    raw = extract_plain_text_for_memory(event)
    db_path = Path(MEMORY_DB_PATH)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO messages (group_id, user_id, ts, message_id, raw_message) VALUES (?, ?, ?, ?, ?)",
            (group_id, user_id, ts, message_id if isinstance(message_id, int) else None, raw),
        )
        conn.execute(
            """INSERT INTO user_stats (user_id, msg_count, last_ts, last_group_id, last_message)
            VALUES (?, 1, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                msg_count = msg_count + 1, last_ts = excluded.last_ts,
                last_group_id = excluded.last_group_id, last_message = excluded.last_message""",
            (user_id, ts, group_id, raw),
        )
        for term in tokenize_terms(raw):
            conn.execute(
                """INSERT INTO user_terms (user_id, term, cnt) VALUES (?, ?, 1)
                ON CONFLICT(user_id, term) DO UPDATE SET cnt = cnt + 1""",
                (user_id, term),
            )


def evaluate_user_profile(user_id, profile):
    if not DEEPSEEK_API_KEY:
        return None
    if not profile:
        return None
    msg_count = profile.get("msg_count", 0)
    last_ts = profile.get("last_ts")
    last_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_ts)) if last_ts else "未知"
    terms = profile.get("top_terms") or []
    keywords = "、".join([f"{t}({c}次)" for t, c in terms]) if terms else "暂无"
    last_msg = profile.get("last_message") or "无"
    prompt = (
        f"根据以下用户在群聊中的统计数据，给有趣、带点调侃的评价：\n"
        f"发言次数: {msg_count}\n最近活跃: {last_time}\n"
        f"高频词汇: {keywords}\n最近消息: {last_msg}\n"
        f"请直接给出评价，不要前缀。"
    )
    import requests as _r
    resource = "v1/chat/completions" if "deepseek" in DEEPSEEK_API_BASE else "chat/completions"
    payload = {"model": DEEPSEEK_MODEL, "messages": [
        {"role": "system", "content": "你是一个幽默的群聊助手，擅长用简短的文字犀利点评群友。"},
        {"role": "user", "content": prompt},
    ]}
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
    try:
        resp = _r.post(urljoin(DEEPSEEK_API_BASE, resource), json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
    except Exception as e:
        logging.error(f"画像评价失败: {e}")
        return None


def get_user_profile(user_id):
    if not ENABLE_MEMORY:
        return None
    db_path = Path(MEMORY_DB_PATH)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT msg_count, last_ts, last_group_id, last_message FROM user_stats WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row:
            return None
        terms = conn.execute(
            "SELECT term, cnt FROM user_terms WHERE user_id = ? ORDER BY cnt DESC LIMIT ?",
            (user_id, PROFILE_TOP_TERMS),
        ).fetchall()
    return {"msg_count": row[0], "last_ts": row[1], "last_group_id": row[2], "last_message": row[3], "top_terms": terms}


def clear_user_profile(user_id):
    if not ENABLE_MEMORY:
        return False
    db_path = Path(MEMORY_DB_PATH)
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM user_stats WHERE user_id = ?", (user_id,))
        conn.execute("DELETE FROM user_terms WHERE user_id = ?", (user_id,))
        conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
    return True


def get_recent_group_messages(group_id, minutes=10, limit=20):
    if not ENABLE_MEMORY:
        return []
    db_path = Path(MEMORY_DB_PATH)
    cutoff = int(time.time()) - minutes * 60
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT raw_message FROM messages WHERE group_id = ? AND ts >= ? ORDER BY ts DESC LIMIT ?",
            (group_id, cutoff, limit),
        ).fetchall()
    messages = [row[0] for row in reversed(rows) if row[0] and row[0].strip()]
    return messages[-limit:]
