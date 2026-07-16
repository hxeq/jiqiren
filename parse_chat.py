# 解析QQ聊天导出文件，提取性格数据
import json, re
from collections import Counter
from pathlib import Path

filepath = r"C:\Users\A\.qq-chat-exporter\exports\985.json"

with open(filepath, "r", encoding="utf-8") as f:
    data = json.load(f)

sender = data["statistics"]["senders"][0]
print("=== 基本信息 ===")
print(f"发送者: {sender['name']} (nickname: {sender.get('nickname', '')})")
print(f"群名: {data['chatInfo']['name']}")
print(f"总消息数: {data['statistics']['totalMessages']}")
print(f"时间范围: {data['statistics']['timeRange']['start']} ~ {data['statistics']['timeRange']['end']}")
print(f"持续天数: {data['statistics']['timeRange']['durationDays']}")

# Extract plain text messages
texts = []
for msg in data["messages"]:
    if msg.get("recalled") or msg.get("system"):
        continue
    content = msg.get("content", {})
    elements = content.get("elements", [])
    parts = []
    for el in elements:
        if el["type"] == "text":
            parts.append(el["data"].get("text", ""))
    full = "".join(parts).strip()
    # Remove reply prefix
    full = re.sub(r"^\[回复[^\]]*\][\n\r]*", "", full)
    if full:
        texts.append(full)

print(f"\n有效文本消息数: {len(texts)}")

# Word frequency analysis
all_text = " ".join(texts)
words = re.findall(r"[\u4e00-\u9fff]{2,}", all_text)
word_freq = Counter(words).most_common(30)
print("\n=== 高频词汇 TOP30 ===")
for w, c in word_freq:
    print(f"  {w}: {c}")

# Emoji usage
emoji = re.findall(r"\[表情\d+\]", all_text)
emoji_freq = Counter(emoji).most_common(10)
print("\n=== 高频表情 ===")
for e, c in emoji_freq:
    print(f"  {e}: {c}")

# Export all texts to a file for analysis
output = Path(r"C:\Users\A\Desktop\qq_bot\chat_data_985.txt")
output.write_text("\n".join(texts), encoding="utf-8")
print(f"\n全部文本已导出到: {output}")

# Print first 200 messages
print("\n=== 前200条消息 ===")
for i, t in enumerate(texts[:200]):
    print(f"{i+1}. {t}")
