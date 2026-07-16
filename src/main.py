# QQ Bot 主入口
# 架构：接收信息层 → 分析信息层 → 回答信息层

import json
import logging
import subprocess as _sp
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# 确保项目根目录在 sys.path 中
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from src.config import (
    ONEBOT_HTTP_POST_PORT, ALLOWED_GROUP_ID,
    TORSNIFF_API_URL, ROOT_DIR,
    BUBBLE_MIN_INTERVAL, BUBBLE_MAX_INTERVAL,
    BUBBLE_BURST_COUNT, BUBBLE_BURST_WINDOW,
    ENABLE_BUBBLE,
)
from src.layers.input_layer import (
    extract_prompt_text, is_at_self, get_all_images, get_at_users,
)
from src.layers.analysis_layer import IntentRouter
from src.layers.response_layer import respond_to_event
from src.services.memory import memory_record_group_message, init_memory_db
from src.services import bubble

_log = logging.getLogger(__name__)


class BotHTTPHandler(BaseHTTPRequestHandler):
    """OneBot 11 反向HTTP 事件处理器"""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("OK".encode("utf-8"))

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)
        try:
            event = json.loads(post_data)
            _log.info(f"收到事件: {json.dumps(event, ensure_ascii=False)[:200]}")

            if event.get("post_type") != "message":
                return self._ok()
            if event.get("message_type") != "group":
                return self._ok()

            group_id = event.get("group_id")
            if group_id != ALLOWED_GROUP_ID:
                return self._ok()

            # === 接收信息层 ===
            memory_record_group_message(event)
            bubble.record_group_activity()

            if not is_at_self(event):
                return self._ok()

            user_id = event.get("user_id")
            message = extract_prompt_text(event)
            at_users = get_at_users(event)
            _log.info(f"群={group_id} 用户={user_id} 消息={message}")

            images, reply_sender = get_all_images(event)

            # === 分析信息层 ===
            router = IntentRouter(message, bool(images), at_users)
            intent, match = router.route()

            _log.info(f"意图: {intent}")

            # === 回答信息层 ===
            respond_to_event(group_id, user_id, intent, match, images, reply_sender, message)

        except Exception as e:
            _log.error(f"处理事件出错: {e}", exc_info=True)
        finally:
            self._ok()

    def _ok(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


def run_server(port=None):
    if port is None:
        port = ONEBOT_HTTP_POST_PORT
    server = HTTPServer(("", port), BotHTTPHandler)
    _log.info(f"启动 HTTP 服务器，监听端口 {port}")
    server.serve_forever()


if __name__ == "__main__":
    init_memory_db()
    if ENABLE_BUBBLE:
        bubble.configure(
            min_interval=BUBBLE_MIN_INTERVAL, max_interval=BUBBLE_MAX_INTERVAL,
            burst_count=BUBBLE_BURST_COUNT, burst_window=BUBBLE_BURST_WINDOW,
            group_id=ALLOWED_GROUP_ID,
        )
        bubble.start()

    torsniff_proc = None
    if TORSNIFF_API_URL:
        exe = ROOT_DIR / "torsniff.exe"
        if exe.exists():
            _log.info("启动 torsniff DHT嗅探器...")
            torsniff_proc = _sp.Popen(
                [str(exe), "--save-to-disk", "--web-addr", ":8080"],
                stdout=_sp.DEVNULL, stderr=_sp.DEVNULL,
            )

    try:
        run_server()
    finally:
        if torsniff_proc:
            torsniff_proc.terminate()
            _log.info("torsniff 已关闭")
