# OneBot API 发送服务
import logging
import requests
from urllib.parse import urljoin
from src.config import ONEBOT_HTTP_API_BASE


def send_group_message(group_id, text):
    payload = {"group_id": group_id, "message": text}
    try:
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "send_group_msg"), json=payload)
        logging.info(f"发送群聊消息结果: {resp.text}")
        from src.services.bubble import record_bot_message
        record_bot_message()
    except Exception as e:
        logging.error(f"发送群聊消息失败: {e}")


def send_group_image(group_id, image_path):
    payload = {
        "group_id": group_id,
        "message": [{"type": "image", "data": {"file": image_path}}]
    }
    try:
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "send_group_msg"), json=payload)
        logging.info(f"发送群聊图片结果: {resp.text}")
    except Exception as e:
        logging.error(f"发送群聊图片失败: {e}")


def send_group_image_from_url(group_id, image_url):
    """下载图片后通过base64发送，绕过OneBot客户端下载问题"""
    import base64
    import requests as rq
    from src.config import _http_proxy
    try:
        proxies = {"http": _http_proxy, "https": _http_proxy} if _http_proxy else None
        img_resp = rq.get(image_url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://www.javbus.com/",
        }, timeout=15, proxies=proxies)
        img_resp.raise_for_status()
        b64 = base64.b64encode(img_resp.content).decode("utf-8")
        payload = {
            "group_id": group_id,
            "message": [{"type": "image", "data": {"file": f"base64://{b64}"}}]
        }
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "send_group_msg"), json=payload)
        logging.info(f"发送base64图片结果: {resp.text}")
    except Exception as e:
        logging.error(f"下载并发送图片失败: {e}")


def fetch_message_by_id(message_id):
    try:
        resp = requests.post(
            urljoin(ONEBOT_HTTP_API_BASE, "get_msg"),
            json={"message_id": int(message_id)}, timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data") if data.get("status") == "ok" else None
    except Exception as e:
        logging.error(f"获取消息 {message_id} 失败: {e}")
        return None


def upload_group_file(group_id, file_path, name):
    payload = {"group_id": group_id, "file": file_path, "name": name}
    try:
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "upload_group_file"), json=payload)
        logging.info(f"上传群文件结果: {resp.text}")
    except Exception as e:
        logging.error(f"上传群文件失败: {e}")


def get_ai_characters(group_id, chat_type=1):
    """获取群 Ai 语音可用声色列表"""
    payload = {"group_id": group_id, "chat_type": chat_type}
    try:
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "get_ai_characters"), json=payload)
        logging.info(f"获取Ai语音声色结果: {resp.text}")
        return resp.json()
    except Exception as e:
        logging.error(f"获取Ai语音声色失败: {e}")
        return None


def send_group_ai_record(group_id, character, text, chat_type=1):
    """发送群 Ai 语音"""
    payload = {"group_id": group_id, "character": character, "text": text, "chat_type": chat_type}
    try:
        resp = requests.post(urljoin(ONEBOT_HTTP_API_BASE, "send_group_ai_record"), json=payload)
        logging.info(f"发送群Ai语音结果: {resp.text}")
        return resp.json()
    except Exception as e:
        logging.error(f"发送群Ai语音失败: {e}")
        return None
