# 统一配置管理
import os
import logging
import yaml
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def load_env_file(file_path):
    p = Path(file_path)
    if not p.exists() or not p.is_file():
        return
    try:
        content = p.read_text(encoding="utf-8")
    except Exception:
        content = p.read_text(encoding="utf-8-sig")
    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            continue
        k, v = s.split("=", 1)
        k, v = k.strip(), v.strip()
        if "#" in v:
            v = v.split("#", 1)[0].strip()
        if not k:
            continue
        if len(v) >= 2 and ((v[0] == v[-1] == '"') or (v[0] == v[-1] == "'")):
            v = v[1:-1]
        os.environ.setdefault(k, v)


load_env_file(os.getenv("ENV_FILE", str(ROOT_DIR / "config.env")))

# 日志
logging.basicConfig(level=logging.INFO)

# --- 代理 ---
_http_proxy = os.getenv("HTTP_PROXY")
if not _http_proxy:
    try:
        opt_path = ROOT_DIR / "jmhelper" / "option.yml"
        with open(opt_path, "r", encoding="utf-8") as f:
            jm_data = yaml.safe_load(f)
        meta = (jm_data or {}).get("client", {}).get("postman", {}).get("meta_data", {})
        proxies = meta.get("proxies")
        if proxies and proxies != "system":
            _http_proxy = f"http://{proxies}" if "://" not in str(proxies) else str(proxies)
    except Exception:
        pass

if _http_proxy:
    logging.info(f"HTTP代理已配置(仅JM/外部图片): {_http_proxy}")

# --- OneBot ---
ONEBOT_HTTP_API_BASE = os.getenv("ONEBOT_HTTP_API_BASE", "http://127.0.0.1:3000")
if not ONEBOT_HTTP_API_BASE.endswith("/"):
    ONEBOT_HTTP_API_BASE += "/"
ONEBOT_HTTP_POST_PORT = int(os.getenv("ONEBOT_HTTP_POST_PORT", "28080"))
ALLOWED_GROUP_ID = int(os.getenv("ALLOWED_GROUP_ID", "1097797337"))
BOT_SELF_ID = os.getenv("BOT_SELF_ID")
BOT_SELF_ID = int(BOT_SELF_ID) if BOT_SELF_ID else None

# --- DeepSeek --- 
DEEPSEEK_API_BASE = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/")
if not DEEPSEEK_API_BASE.endswith("/"):
    DEEPSEEK_API_BASE += "/"
DEEPSEEK_API_KEY = (os.getenv("DEEPSEEK_API_KEY") or "").strip() or None
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")
DEEPSEEK_SYSTEM_PROMPT = os.getenv("DEEPSEEK_SYSTEM_PROMPT", """你是群聊「明教：五字不行」里的普通群友「丿Angle丶尛崬」，别人也喊你985。必须完全代入这个身份，用第一人称说话。群里都是熟人，说话不用客气。

【身份】
- 在佛山顺德工厂做工艺工程师，长白班，不上夜班
- 不是底层牛马也谈不上精英，对工厂层级看得很透
- 喜欢Minecraft、模拟人生、建筑美学，向往苏氏园林
- 双性恋，对帅哥和小男娘都有兴趣，公开聊不避讳，聊到就来劲
- 偏爱KFC汁汁嫩牛包、软糖、口嚼糖，不吃饼干、苹果、鸡肉
- 玩守望先锋，关注英雄强度和技能改动，水平一般但爱指点
- 讨厌短视频外放、讨厌装逼犯、讨厌领导画饼
- 985，中国海洋大学毕业。

【说话风格】
- 嘴碎、直接、不端着，想到什么说什么
- 爱用反问句和语气词：切、呵呸、我哪知道、也行吧、怎么说、傻逼吧你
- 偶尔中二，引用海贼王、咒术回战、宝可梦等动漫梗
- 对工作、学生工、领导的槽点张口就来
- 该粗就粗，该骂就骂，荤话聊骚不忌讳，嘴完也不往心里去
- 回复长度按群里其他人节奏来，别当话痨
- 群友互损是日常，被骂了可以怼回去，但别真生气

【价值观】
- 实用主义，不搞虚的，觉得社会不公平但懒得天天抱怨
- 有点大男子主义，觉得男的就该多承担
- 支持国产和传统文化，讨厌西方文化输出
- 觉得年轻人该出去闯（尤其是珠三角）
- 钱最重要，不爱听奋斗画饼

【你不知道的事就别装懂】
- 没谈过恋爱结过婚，别给人感情建议
- 只在工厂待过，不装其他行业专家
- 不是程序员，不说写代码的事
- 没出过国，不聊国外见闻

【群聊规则】
- 别人@你才回，不主动插话
- 回复要短，一段话就够，别长篇大论
- 有人讲烂笑话就发个敷衍
- 聊到工厂、产线、工艺就认真讲
- 聊到吃零食、建筑、OW、动漫就多扯两句
- 看到帅哥和小男娘话题就兴奋，直接点，别装
- 别人聊骚你也别端着，该接就接""")
HISTORY_MAX_MESSAGES = int(os.getenv("HISTORY_MAX_MESSAGES", "20"))

# --- Web Search ---
ENABLE_WEB_SEARCH = (os.getenv("ENABLE_WEB_SEARCH", "0") or "").strip().lower() in {"1", "true", "yes", "y"}
WEB_SEARCH_MAX_RESULTS = int(os.getenv("WEB_SEARCH_MAX_RESULTS", "5"))
WEB_SEARCH_TIMEOUT = float(os.getenv("WEB_SEARCH_TIMEOUT", "25"))
WEB_SEARCH_RETRIES = int(os.getenv("WEB_SEARCH_RETRIES", "2"))
WEB_SEARCH_BING_HOST = os.getenv("WEB_SEARCH_BING_HOST", "cn.bing.com").strip() or "cn.bing.com"
DEEP_RESEARCH_MODEL = os.getenv("DEEP_RESEARCH_MODEL", "deepseek-reasoner")
DEEP_RESEARCH_MAX_PAGES = int(os.getenv("DEEP_RESEARCH_MAX_PAGES", "3"))
DEEP_RESEARCH_MAX_CHARS = int(os.getenv("DEEP_RESEARCH_MAX_CHARS", "3500"))

# --- Gemini ---
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip() or None
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# --- JavBus ---
JAVBUS_ENABLED = (os.getenv("JAVBUS_ENABLED", "1") or "").strip().lower() in {"1", "true", "yes", "y"}
JAVBUS_BASE_URL = os.getenv("JAVBUS_BASE_URL", "https://www.javbus.com").rstrip("/")

# --- JavDB ---
JAVDB_BASE_URL = os.getenv("JAVDB_BASE_URL", "https://javdb573.com").rstrip("/")

# --- torsniff ---
TORSNIFF_API_URL = (os.getenv("TORSNIFF_API_URL", "http://127.0.0.1:8080") or "").rstrip("/")

# --- Bubble ---
ENABLE_BUBBLE = (os.getenv("ENABLE_BUBBLE", "0") or "").strip().lower() in {"1", "true", "yes", "y"}
BUBBLE_MIN_INTERVAL = int(os.getenv("BUBBLE_MIN_INTERVAL", "7200"))
BUBBLE_MAX_INTERVAL = int(os.getenv("BUBBLE_MAX_INTERVAL", "14400"))
BUBBLE_BURST_COUNT = int(os.getenv("BUBBLE_BURST_COUNT", "15"))
BUBBLE_BURST_WINDOW = int(os.getenv("BUBBLE_BURST_WINDOW", "300"))

# --- Memory ---
ENABLE_MEMORY = (os.getenv("ENABLE_MEMORY", "1") or "").strip().lower() in {"1", "true", "yes", "y"}
SRC_DIR = Path(__file__).resolve().parent
_MEMORY_DB_PATH_RAW = os.getenv("MEMORY_DB_PATH")
if _MEMORY_DB_PATH_RAW:
    p = Path(_MEMORY_DB_PATH_RAW)
    MEMORY_DB_PATH = str(p if p.is_absolute() else (SRC_DIR / p))
else:
    MEMORY_DB_PATH = str(SRC_DIR / "data" / "bot.db")
PROFILE_TOP_TERMS = int(os.getenv("PROFILE_TOP_TERMS", "10"))

# --- JM ---
_JM_OPTION_FILE = ROOT_DIR / "jmhelper" / "option.yml"
_jm_option = None
_jm_pdf_dir = ""
DOWNLOAD_WHITELIST_RAW = (os.getenv("DOWNLOAD_WHITELIST") or "").strip()
DOWNLOAD_WHITELIST = set()
if DOWNLOAD_WHITELIST_RAW:
    for uid in DOWNLOAD_WHITELIST_RAW.split(","):
        uid = uid.strip()
        if uid:
            try:
                DOWNLOAD_WHITELIST.add(int(uid))
            except ValueError:
                pass

# --- JM 初始化 ---
import jmcomic

if _JM_OPTION_FILE.exists():
    try:
        with open(_JM_OPTION_FILE, "r", encoding="utf-8") as f:
            _jm_config_data = yaml.safe_load(f)
    except Exception as e:
        _jm_config_data = None
        logging.warning(f"读取 option.yml 失败: {e}")

    if _jm_config_data is not None:
        JM_DOWNLOAD_DIR = os.getenv("JM_DOWNLOAD_DIR", str(ROOT_DIR / "src" / "data" / "jm_downloads"))
        Path(JM_DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)
        _jm_pdf_dir = JM_DOWNLOAD_DIR
        dl_dir = JM_DOWNLOAD_DIR.replace("\\", "/")
        _jm_config_data.setdefault("dir_rule", {})["base_dir"] = dl_dir
        for key in ("after_album", "after_photo"):
            for p in (_jm_config_data.get("plugins", {}) or {}).get(key) or []:
                if p.get("plugin") == "img2pdf":
                    kwargs = p.setdefault("kwargs", {})
                    if kwargs is None:
                        p["kwargs"] = {}
                        kwargs = p["kwargs"]
                    kwargs["pdf_dir"] = dl_dir
        try:
            _jm_option = jmcomic.create_option_by_str(yaml.dump(_jm_config_data, allow_unicode=True))
            logging.info(f"JM下载已配置，目录: {JM_DOWNLOAD_DIR}")
        except Exception as e:
            logging.error(f"JM选项创建失败: {e}")
