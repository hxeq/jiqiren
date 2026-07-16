# 回答信息层 (Response Layer)
# 生成回复 / 格式化输出 / 发送消息

import time
import logging
import re
import threading
from src.services.onebot_api import send_group_message, send_group_image, send_group_image_from_url, upload_group_file, get_ai_characters, send_group_ai_record
from src.services.ai import call_deepseek
from src.services.web_search import web_search, deep_research_pages
from src.config import (
    DEEPSEEK_MODEL, DEEP_RESEARCH_MODEL,
    ALLOWED_GROUP_ID, ENABLE_WEB_SEARCH,
    JAVBUS_ENABLED, JAVBUS_BASE_URL,
    JAVDB_BASE_URL,
    TORSNIFF_API_URL,
    DOWNLOAD_WHITELIST,
    BOT_SELF_ID,
)


def _send_long_message(group_id, text):
    """将长文本拆分为单句逐条发送"""
    if not text:
        return
    sentences = re.split(r'(?<=[。！？；\n])\s*', text)
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        send_group_message(group_id, s)
        time.sleep(0.3)


def _get_help_text():
    return (
        "=== 命令列表 ===\n"
        "\n"
        "【番号查询】\n"
        "  查番 <番号>     - 查详情+磁力链\n"
        "  搜番 <关键词>   - 搜索番号\n"
        "  查艺人 <名字>   - 查艺人影片\n"
        "\n"
        "【种子搜索】\n"
        "  搜种 <关键词>   - 搜索DHT种子\n"
        "  最新种子         - 最新种子\n"
        "  种子统计         - 统计信息\n"
        "\n"
        "【漫画下载】\n"
        "  搜漫画 <关键词>  - 搜索JM漫画\n"
        "  下载 <ID>        - 下载漫画PDF\n"
        "  查本子 <ID>      - 查漫画信息\n"
        "\n"
        "【AI功能】\n"
        "  (任意文字)       - DeepSeek对话\n"
        "  /s <问题>        - 联网搜索\n"
        "  深度搜索 <问题>   - 深度研究\n"
        "\n"
        "【Ai语音】\n"
        "  语音列表         - 查看声色\n"
        "  说话 <声色> <文本> - 发送语音\n"
        "\n"
        "【用户画像】\n"
        "  画像             - 查看画像\n"
        "  清空画像         - 清除画像\n"
        "  @某人 点评      - 点评他人\n"
        "\n"
        "【其他】\n"
        "  帮助 / 命令      - 显示本列表"
    )


def respond_to_event(group_id, user_id, intent, match, images, reply_sender, prompt_text):
    """
    根据分析层的结果生成回复。
    这是回答层的核心调度函数。
    """
    reply = None

    if intent == "help":
        reply = _get_help_text()

    elif intent == "profile_clear":
        from src.services.memory import clear_user_profile
        ok = clear_user_profile(user_id)
        reply = "已清空画像" if ok else "未开启画像功能"

    elif intent == "profile_query":
        reply = _handle_profile_query(user_id)

    elif intent == "voice_list":
        _handle_voice_list_async(group_id, user_id)
        return

    elif intent == "voice_send":
        character = match.group(1).strip()
        text = match.group(2).strip()
        _handle_voice_send_async(group_id, user_id, character, text)
        return

    elif intent in ("download", "jm_search", "jm_info",
                    "torrent_search", "torrent_latest", "torrent_stats",
                    "javbus_search", "javbus_detail", "javbus_actress"):
        if DOWNLOAD_WHITELIST and user_id not in DOWNLOAD_WHITELIST:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 你没有使用权限")
            return

        if intent == "download":
            _handle_download_async(group_id, user_id, match.group(1))
        elif intent == "jm_search":
            _handle_jm_search_async(group_id, user_id, match.group(1).strip())
        elif intent == "jm_info":
            _handle_jm_info_async(group_id, user_id, match.group(1).strip())
        elif intent == "torrent_search":
            _handle_torrent_search_async(group_id, user_id, match.group(1).strip())
        elif intent == "torrent_latest":
            _handle_torrent_latest_async(group_id, user_id)
        elif intent == "torrent_stats":
            _handle_torrent_stats_async(group_id, user_id)
        elif intent == "javbus_search":
            _handle_javbus_search_async(group_id, user_id, match.group(1).strip())
        elif intent == "javbus_detail":
            want_cover = bool(images) or bool(match.group(2))
            _handle_javbus_detail_async(group_id, user_id, match.group(1).strip(), want_cover)
        elif intent == "javbus_actress":
            name = match.group(1).strip()
            page = int(match.group(2)) if match.group(2) else 1
            _handle_javbus_actress_async(group_id, user_id, name, page)
        return

    elif intent == "time":
        reply = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    elif intent in ("web_search", "deep_search"):
        web_query = match
        _handle_web_search_async(group_id, user_id, web_query, intent)
        return

    elif intent == "review":
        _handle_review_async(group_id, user_id, match)
        return

    elif intent == "chat":
        _handle_chat_async(group_id, user_id, prompt_text)
        return

    if reply:
        send_group_message(group_id, reply)


# --- 画像 ---
def _handle_profile_query(user_id):
    from src.services.memory import get_user_profile, evaluate_user_profile
    profile = get_user_profile(user_id)
    if not profile:
        return "暂无画像数据"
    last_ts = profile.get("last_ts")
    last_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_ts)) if last_ts else "未知"
    terms = profile.get("top_terms") or []
    keywords = "、".join([t for t, _ in terms]) if terms else "暂无"
    reply = f"消息数: {profile.get('msg_count')}\n最近活跃: {last_time}\n关键词: {keywords}"
    evaluation = evaluate_user_profile(user_id, profile)
    if evaluation:
        reply += f"\n\nAI点评: {evaluation}"
    return reply


# --- 异步处理器 ---

def _handle_download_async(group_id, user_id, content_id):
    def _job():
        try:
            from src.services.jmcomic import download_jm_by_id
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 开始下载 {content_id}…")
            title, pdf_paths = download_jm_by_id(content_id)
            for pdf_path in pdf_paths:
                upload_group_file(group_id, str(pdf_path), pdf_path.name)
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 已上传群文件：{title}（共{len(pdf_paths)}章）")
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 下载失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_jm_search_async(group_id, user_id, keyword):
    def _job():
        try:
            from src.services.jmcomic import search_jm
            items = search_jm(keyword, page=1, limit=5)
            if not items:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 没有找到结果")
                return
            lines = [f"{i+1}. {title} (ID: {cid})" for i, (cid, title, _) in enumerate(items)]
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索结果:\n" + "\n".join(lines))
            for cid, title, cover_url in items:
                try:
                    send_group_image_from_url(group_id, cover_url)
                except Exception as e:
                    logging.error(f"发送封面失败 {cid}: {e}")
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_jm_info_async(group_id, user_id, content_id):
    def _job():
        try:
            from src.services.jmcomic import get_album_info
            title, cover_url = get_album_info(content_id)
            send_group_message(group_id, f"[CQ:at,qq={user_id}] {title}")
            try:
                send_group_image_from_url(group_id, cover_url)
            except Exception as e:
                logging.error(f"发送封面失败: {e}")
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 查询失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_javbus_search_async(group_id, user_id, keyword):
    def _job():
        try:
            if not JAVBUS_ENABLED:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] JavBus搜索未启用")
                return
            from src.services.javbus import search_javbus
            results = search_javbus(keyword)
            if not results:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 没有找到结果")
                return
            lines = []
            for r in results[:10]:
                title = r.get("title", "")
                if title:
                    lines.append(f"{r['code']} {title}")
                else:
                    lines.append(r["code"])
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索结果:\n" + "\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_javbus_detail_async(group_id, user_id, code, with_cover=False):
    def _job():
        try:
            if not JAVBUS_ENABLED:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] JavBus查询未启用")
                return
            from src.services.javbus import fetch_javbus_detail, fetch_javbus_magnets
            info = fetch_javbus_detail(code)
            parts = [f'番号: {info.get("code", code)}']
            if info.get("title"): parts.append(f'标题: {info["title"]}')
            if info.get("date"): parts.append(f'日期: {info["date"]}')
            if info.get("duration"): parts.append(f'时长: {info["duration"]}')
            if info.get("director"): parts.append(f'导演: {info["director"]}')
            if info.get("maker"): parts.append(f'制作商: {info["maker"]}')
            if info.get("series"): parts.append(f'系列: {info["series"]}')
            tags = info.get("tags") or []
            if tags: parts.append("标签: " + " ".join(["#" + t for t in tags[:5]]))
            actresses = info.get("actresses") or []
            if actresses: parts.append("演员: " + ", ".join(actresses[:5]))
            gid = info.get("gid")
            uc = info.get("uc", "0")
            img = info.get("cover", "")
            if gid:
                try:
                    magnets = fetch_javbus_magnets(code, gid, img, uc)
                    if magnets:
                        magnet_lines = []
                        for i, mag in enumerate(magnets[:5], 1):
                            name = mag.get("name", "无名称")
                            link = mag.get("link", "")
                            size = mag.get("size", "")
                            extra = f" [{size}]" if size else ""
                            magnet_lines.append(f"  {i}. {name}{extra}\n     {link}")
                        parts.append("磁力链接:\n" + "\n".join(magnet_lines))
                except Exception as e:
                    logging.error(f"获取磁力失败: {e}")
            parts.append(f'链接: {info.get("detailUrl", "")}')
            send_group_message(group_id, f"[CQ:at,qq={user_id}] " + "\n".join(parts))
            if with_cover:
                cover = info.get("cover")
                if cover:
                    try:
                        send_group_image_from_url(group_id, cover)
                    except Exception as e:
                        logging.error(f"发送封面失败: {e}")
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 查询失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_javbus_actress_async(group_id, user_id, name, page):
    def _job():
        try:
            if not JAVBUS_ENABLED:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] JavBus搜索未启用")
                return
            from src.services.javbus import search_javbus_star, fetch_star_movies
            star_id, star_name = search_javbus_star(name)
            if not star_id:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 没有在数据库找到")
                return
            display_name, movies, has_next = fetch_star_movies(star_id, page)
            if not movies:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 没有在数据库找到")
                return
            total = len(movies)
            lines = [f'艺人: {display_name or star_name} (第{page}页, 共{total}条)']
            for i, m in enumerate(movies, 1):
                code = m.get("code", "")
                title = m.get("title", "")
                date = m.get("date", "")
                lines.append(f"  {i}. {code} {title} ({date})" if date else f"  {i}. {code} {title}")
            if has_next:
                lines.append(f'下一页: @机器人 查艺人 {name} {page+1}')
            send_group_message(group_id, f"[CQ:at,qq={user_id}] " + "\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 查询失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_torrent_search_async(group_id, user_id, keyword):
    def _job():
        try:
            from src.services.torsniff import search_torsniff, format_torrent_size
            results = search_torsniff(keyword)
            if not results:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 没有找到结果")
                return
            lines = []
            for r in results[:5]:
                name = r.get("name", r.get("info_hash", ""))
                magnet = r.get("magnet", "")
                size_str = format_torrent_size(r.get("length", 0))
                lines.append(f"{name}\n  大小: {size_str}\n  链接: {magnet}")
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索结果:\n" + "\n\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_torrent_latest_async(group_id, user_id):
    def _job():
        try:
            from src.services.torsniff import get_torsniff_latest, format_torrent_size
            results = get_torsniff_latest(5)
            if not results:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 暂无种子数据")
                return
            lines = []
            for r in results:
                name = r.get("name", r.get("info_hash", ""))
                magnet = r.get("magnet", "")
                size_str = format_torrent_size(r.get("length", 0))
                lines.append(f"{name}\n  大小: {size_str}\n  链接: {magnet}")
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 最新种子:\n" + "\n\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 获取失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_torrent_stats_async(group_id, user_id):
    def _job():
        try:
            from src.services.torsniff import get_torsniff_stats
            stats = get_torsniff_stats()
            lines = [f"种子总数: {stats.get('total_torrents', 'N/A')}"]
            if stats.get("uptime"): lines.append(f"运行时间: {stats['uptime']}")
            if stats.get("last_24h_torrents") is not None: lines.append(f"24h新增: {stats['last_24h_torrents']}")
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 种子统计:\n" + "\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 获取失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_web_search_async(group_id, user_id, query, mode):
    def _job():
        try:
            web_results = web_search(query)
            page_contexts = None
            model_name = DEEPSEEK_MODEL
            if mode == "deep_search":
                page_contexts = deep_research_pages(web_results)
                model_name = DEEP_RESEARCH_MODEL
            reply = call_deepseek(user_id, query, web_results=web_results, web_pages=page_contexts, model_name=model_name)
            _send_long_message(group_id, reply)
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 搜索失败：{e}")
    threading.Thread(target=_job, daemon=True).start()

def _handle_review_async(group_id, user_id, target_user_id):
    def _job():
        try:
            from src.services.memory import get_user_profile, evaluate_user_profile
            profile = get_user_profile(target_user_id)
            if not profile:
                send_group_message(group_id, f"[CQ:at,qq={target_user_id}] 暂无画像数据")
                return
            msg_count = profile.get("msg_count", 0)
            last_ts = profile.get("last_ts")
            last_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_ts)) if last_ts else "未知"
            terms = profile.get("top_terms") or []
            keywords = "、".join([f"{t}({c}次)" for t, c in terms]) if terms else "暂无"
            reply = f"[CQ:at,qq={target_user_id}]\n消息数: {msg_count}\n最近活跃: {last_time}\n关键词: {keywords}"
            evaluation = evaluate_user_profile(target_user_id, profile)
            if evaluation:
                reply += f"\n\nAI点评: {evaluation}"
            send_group_message(group_id, reply)
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 点评失败：{e}")
    threading.Thread(target=_job, daemon=True).start()


def _handle_chat_async(group_id, user_id, prompt_text):
    def _job():
        try:
            reply = call_deepseek(user_id, prompt_text)
            _send_long_message(group_id, reply)
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] AI 调用失败：{e}")
    threading.Thread(target=_job, daemon=True).start()


def _handle_voice_list_async(group_id, user_id):
    def _job():
        try:
            result = get_ai_characters(group_id)
            if not result or result.get("status") != "ok":
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 获取声色列表失败")
                return
            data = result.get("data", [])
            if not data:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 暂无可用的Ai语音声色")
                return
            lines = []
            for group_item in data:
                voice_type = group_item.get("type", "未知类型")
                characters = group_item.get("characters", [])
                if not characters:
                    continue
                lines.append(f"\n【{voice_type}】")
                for ch in characters:
                    ch_id = ch.get("character_id", "")
                    ch_name = ch.get("character_name", "")
                    lines.append(f"  {ch_id} - {ch_name}")
            if not lines:
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 暂无可用的Ai语音声色")
                return
            lines.append(f"\n使用方式: @机器人 说话 <声色ID> <文本>")
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 可用声色:" + "\n".join(lines))
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 获取声色列表失败：{e}")
    threading.Thread(target=_job, daemon=True).start()


def _handle_voice_send_async(group_id, user_id, character, text):
    def _job():
        try:
            result = send_group_ai_record(group_id, character, text)
            if not result or result.get("status") != "ok":
                send_group_message(group_id, f"[CQ:at,qq={user_id}] 发送语音失败")
                return
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 已发送Ai语音")
        except Exception as e:
            send_group_message(group_id, f"[CQ:at,qq={user_id}] 发送语音失败：{e}")
    threading.Thread(target=_job, daemon=True).start()
