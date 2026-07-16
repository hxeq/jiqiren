# OneBot 11 常用接口本地脱机文档

---

## 发送群聊文本消息
接口：/send_group_msg
方法：POST

**请求参数：**
- group_id (int)：群号，必填
- message (array)：消息内容，必填
  - 每个元素为消息段对象，如：
    - type: text
      data: { text: "内容" }

**请求示例：**
```json
{
  "group_id": 370450326,
  "message": [
    { "type": "text", "data": { "text": "HelloKitty" } }
  ]
}
```

**返回示例：**
```json
{
  "status": "ok",
  "retcode": 0,
  "data": { "message_id": 696124706 },
  "message": "",
  "wording": ""
}
```

---

## 发送群聊回复消息
接口：/send_group_msg
方法：POST

**请求参数：**
- group_id (int)：群号，必填
- message (array)：消息内容，必填
  - type: reply
    data: { id: 要回复的消息id }
  - type: text
    data: { text: "回复内容" }

**请求示例：**
```json
{
  "group_id": 379450326,
  "message": [
    { "type": "reply", "data": { "id": 1263753202 } },
    { "type": "text", "data": { "text": "回复你了" } }
  ]
}
```

**返回示例：**
```json
{
  "status": "ok",
  "retcode": 0,
  "data": { "message_id": 696124706 },
  "message": "",
  "wording": ""
}
```

---

## 获取群信息
接口：/get_group_info
方法：POST

**请求参数：**
- group_id (int)：群号，必填

**请求示例：**
```json
{
  "group_id": 1009098331
}
```

**返回示例：**
```json
{
  "status": "ok",
  "retcode": 0,
  "data": {
    "group_id": 1009098331,
    "group_name": "测试",
    "group_memo": "",
    "group_create_time": 1766228302,
    "member_count": 3,
    "max_member_count": 200,
    "remark_name": "",
    "avatar_url": "https://p.qlogo.cn/gh/1009098331/1009098331/0",
    "owner_id": 1234567,
    "is_top": false,
    "shut_up_all_timestamp": 0,
    "shut_up_me_timestamp": 1770360153,
    "is_freeze": false,
    "active_member_count": 0
  },
  "message": "",
  "wording": ""
}
```

---

## 获取群成员列表
接口：/get_group_member_list
方法：POST

**请求参数：**
- group_id (int)：群号，必填
- no_cache (bool)：是否不使用缓存，选填，默认false

**请求示例：**
```json
{
  "group_id": 1009098331
}
```

**返回示例（部分字段）：**
```json
{
  "status": "ok",
  "retcode": 0,
  "data": [
    {
      "group_id": 1009098331,
      "user_id": 123456,
      "nickname": "张三",
      "card": "管理员",
      "card_or_nickname": "管理员",
      "sex": "male",
      "age": 18,
      "area": "北京",
      "level": "群员",
      "qq_level": 10,
      "join_time": 1766228302,
      "last_sent_time": 1766228302,
      "title_expire_time": 0,
      "unfriendly": false,
      "card_changeable": true,
      "is_robot": false,
      "shut_up_timestamp": 0,
      "role": "member",
      "title": ""
    }
  ],
  "message": "",
  "wording": ""
}
```

---

> 本文档为本地脱机整理，字段含义、更多参数及返回内容详见官方文档。