# AI 服务：DeepSeek 对话 + Gemini 图像识别
import json
import logging
import re
import requests
from src.config import (
    DEEPSEEK_API_BASE, DEEPSEEK_API_KEY, DEEPSEEK_MODEL, DEEPSEEK_SYSTEM_PROMPT, HISTORY_MAX_MESSAGES,
    GEMINI_API_KEY, GEMINI_MODEL, _http_proxy,
)

_user_histories = {}

def call_deepseek(user_id, user_text, *, web_results=None, web_pages=None, model_name=None):
    if not DEEPSEEK_API_KEY:
        return "未配置 DEEPSEEK_API_KEY"
    if model_name is None:
        model_name = DEEPSEEK_MODEL

    system = DEEPSEEK_SYSTEM_PROMPT
    if web_pages:
        before = "\n".join(web_pages[:5])
        system += f"\n\n以下是搜索到的相关网页内容，请基于这些信息回答用户问题：\n{before}"

    history = _user_histories.get(user_id, [])
    messages = [{"role": "system", "content": system}]
    messages.extend(history)

    user_content = user_text
    if web_results:
        links = "\n".join([f"- {r['title']}: {r['url']}" for r in web_results[:5]])
        user_content = f"搜索关键词: {user_text}\n\n搜索结果:\n{links}\n\n请根据搜索结果回答用户的问题。"

    messages.append({"role": "user", "content": user_content})

    payload = {"model": model_name, "messages": messages}
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    resource = "v1/chat/completions" if "deepseek" in DEEPSEEK_API_BASE else "chat/completions"
    try:
        resp = requests.post(
            f"{DEEPSEEK_API_BASE}{resource}",
            json=payload, headers=headers, timeout=60,
            proxies={"http": None, "https": None},
        )
        resp.raise_for_status()
        data = resp.json()
        content = (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
        content = re.sub(r'（[^）]*）', '', content).strip()
        new_history = history + [{"role": "user", "content": user_text}, {"role": "assistant", "content": content}]
        if len(new_history) > HISTORY_MAX_MESSAGES:
            new_history = new_history[-HISTORY_MAX_MESSAGES:]
        _user_histories[user_id] = new_history
        return content
    except Exception as e:
        logging.error(f"调用 DeepSeek 失败: {e}")
        return "调用 DeepSeek 失败"

def analyze_image_with_gemini(image_url, prompt="描述这张图片"):
    if not GEMINI_API_KEY:
        raise RuntimeError("未配置 GEMINI_API_KEY")
    payload = {
        "model": GEMINI_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        }],
    }
    headers = {
        "Authorization": f"Bearer {GEMINI_API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        proxies = {"http": _http_proxy, "https": _http_proxy} if _http_proxy else None
        resp = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
            json=payload, headers=headers, timeout=30, proxies=proxies,
        )
        resp.raise_for_status()
        data = resp.json()
        return (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
    except Exception as e:
        logging.error(f"Gemini 识别失败: {e}")
        raise
