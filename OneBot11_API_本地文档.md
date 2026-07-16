# OneBot 11 & Milky API 本地文档

## 1. 官方文档入口
- 部署文档：https://api.luckylillia.com/doc-5341902.md
- OneBot 11 接口说明：https://api.luckylillia.com/doc-7202281.md
- HTTP 调用/接收消息：https://api.luckylillia.com/doc-5416163.md
- Websocket 发送/接受消息：https://api.luckylillia.com/doc-5416167.md
- Token鉴权：https://api.luckylillia.com/doc-7948595.md
- Milky 接口说明：https://api.luckylillia.com/doc-7842052.md
- Satori 接口说明：https://api.luckylillia.com/doc-7573785.md

---

## 2. 常用 API 分类

### 用户相关
- 点赞：https://api.luckylillia.com/api-149035376.md
- 好友列表：https://api.luckylillia.com/api-144641318.md
- 好友列表（带分组）：https://api.luckylillia.com/api-226464338.md
- 删除好友：https://api.luckylillia.com/api-227239179.md
- 处理好友申请：https://api.luckylillia.com/api-149701143.md
- 设置好友备注：https://api.luckylillia.com/api-234354198.md
- 获取陌生人信息：https://api.luckylillia.com/api-156648733.md
- 设置个人头像：https://api.luckylillia.com/api-156152067.md
- 好友戳一戳（双击头像）：https://api.luckylillia.com/api-226620269.md
- 获取我赞过谁列表：https://api.luckylillia.com/api-227239501.md
- 获取谁赞过我列表：https://api.luckylillia.com/api-247993651.md
- 获取官方机器人QQ号范围：https://api.luckylillia.com/api-170602981.md
- 移动好友分组：https://api.luckylillia.com/api-234354495.md
- 获取QQ或QQ群头像：https://api.luckylillia.com/api-318211672.md
- 获取被过滤好友请求：https://api.luckylillia.com/api-356195357.md
- 处理被过滤好友请求：https://api.luckylillia.com/api-356196496.md
- 设置登录号资料：https://api.luckylillia.com/api-387248605.md
- 设置输入状态：https://api.luckylillia.com/api-449484306.md

### 群组相关
- 获取群列表：https://api.luckylillia.com/api-120761715.md
- 获取群信息：https://api.luckylillia.com/api-147864169.md
- 获取群成员列表：https://api.luckylillia.com/api-120763084.md
- 获取群成员信息：https://api.luckylillia.com/api-129962341.md
- 群员戳一戳（双击头像）：https://api.luckylillia.com/api-226620319.md
- 获取群系统消息：https://api.luckylillia.com/api-227238038.md
- 处理加群请求：https://api.luckylillia.com/api-149642556.md
- 退群：https://api.luckylillia.com/api-149642881.md
- 设置群管理员：https://api.luckylillia.com/api-150140186.md
- 设置群名片：https://api.luckylillia.com/api-150140187.md
- 群禁言：https://api.luckylillia.com/api-150140189.md
- 群全体禁言：https://api.luckylillia.com/api-150140196.md
- 获取被禁言群员列表：https://api.luckylillia.com/api-311303893.md
- 设置群名：https://api.luckylillia.com/api-150140247.md
- 批量踢出群成员：https://api.luckylillia.com/api-327231780.md
- 群踢人：https://api.luckylillia.com/api-150140250.md
- 设置群头衔：https://api.luckylillia.com/api-224355364.md
- 群荣誉：https://api.luckylillia.com/api-174681709.md
- 获取群精华消息：https://api.luckylillia.com/api-174674213.md
- 设置群精华消息：https://api.luckylillia.com/api-227234474.md
- 删除群精华消息：https://api.luckylillia.com/api-227234575.md
- 获取群 @全体成员 剩余次数：https://api.luckylillia.com/api-227238875.md
- 发送群公告：https://api.luckylillia.com/api-227239056.md
- 获取群公告：https://api.luckylillia.com/api-170585759.md
- 群打卡：https://api.luckylillia.com/api-232894230.md
- 设置群消息接收方式：https://api.luckylillia.com/api-234356893.md
- 设置群备注：https://api.luckylillia.com/api-234358974.md
- 获取已过滤的加群通知：https://api.luckylillia.com/api-227239481.md
- 上传群相册：https://api.luckylillia.com/api-371578207.md
- 获取群相册列表：https://api.luckylillia.com/api-371903958.md
- 创建群相册：https://api.luckylillia.com/api-371912372.md
- 删除群相册：https://api.luckylillia.com/api-377144215.md
- 获取群相册媒体列表：https://api.luckylillia.com/api-449542365.md
- 删除群公告：https://api.luckylillia.com/api-377208720.md
- 设置群头像：https://api.luckylillia.com/api-449678411.md

### 消息相关
- 发送群聊文本消息：https://api.luckylillia.com/api-226300081.md
- 发送群聊回复消息：https://api.luckylillia.com/api-226300082.md
- 发送群聊@消息：https://api.luckylillia.com/api-226302513.md
- 发送群聊图片：https://api.luckylillia.com/api-226391767.md
- 发送群聊文字+图片：https://api.luckylillia.com/api-226300086.md
- 发送群聊系统表情：https://api.luckylillia.com/api-226300088.md
- 发送群聊语音消息：https://api.luckylillia.com/api-226392170.md
- 发送群聊视频消息：https://api.luckylillia.com/api-226393202.md
- 发送群聊超级表情 骰子：https://api.luckylillia.com/api-226300095.md
- 发送群聊超级表情 猜拳：https://api.luckylillia.com/api-226300096.md
- 发送群聊QQ音乐卡片：https://api.luckylillia.com/api-226300098.md
- 发送群聊网易云音乐卡片：https://api.luckylillia.com/api-226300099.md
- 发送群聊自定义音乐卡片：https://api.luckylillia.com/api-226300100.md
- 发送群聊卡片(json)消息：https://api.luckylillia.com/api-252772577.md
- 发送群聊合并转发消息：https://api.luckylillia.com/api-226189162.md
- 长连接接收消息：https://api.luckylillia.com/api-308870539.md
- 转发单条好友消息：https://api.luckylillia.com/api-168354013.md
- 转发单条群消息：https://api.luckylillia.com/api-168362359.md
- 获取消息详情：https://api.luckylillia.com/api-147574979.md
- 撤回消息：https://api.luckylillia.com/api-124033506.md
- 获取消息文件详情：https://api.luckylillia.com/api-156061303.md
- 获取消息图片详情：https://api.luckylillia.com/api-151567554.md
- 获取消息语音详情：https://api.luckylillia.com/api-151571424.md
- 表情回应消息：https://api.luckylillia.com/api-167098304.md
- 获取好友历史消息记录：https://api.luckylillia.com/api-227239657.md
- 获取群历史消息：https://api.luckylillia.com/api-156808591.md
- 获取转发消息详情：https://api.luckylillia.com/api-159742006.md
- 标记消息已读：https://api.luckylillia.com/api-227239139.md
- 语音消息转文字：https://api.luckylillia.com/api-308868025.md
- 发送群 Ai 语音：https://api.luckylillia.com/api-333741857.md
- 获取群 Ai 语音可用声色列表：https://api.luckylillia.com/api-333736037.md
- 发送戳一戳（双击头像）：https://api.luckylillia.com/api-440902553.md

### 文件相关
- 上传群文件：https://api.luckylillia.com/api-155975222.md
- 群文件转永久：https://api.luckylillia.com/api-363202170.md
- 删除群文件：https://api.luckylillia.com/api-227237095.md
- 移动群文件：https://api.luckylillia.com/api-349842098.md
- 创建群文件文件夹：https://api.luckylillia.com/api-227237287.md
- 删除群文件文件夹：https://api.luckylillia.com/api-227237610.md
- 获取群文件系统信息：https://api.luckylillia.com/api-349841637.md
- 获取群根目录文件列表：https://api.luckylillia.com/api-227237874.md
- 获取群子目录文件列表：https://api.luckylillia.com/api-340139786.md
- 重命名群文件文件夹名：https://api.luckylillia.com/api-343325366.md
- 重命名群文件名：https://api.luckylillia.com/api-427869412.md
- 获取群文件资源链接：https://api.luckylillia.com/api-227239277.md
- 获取私聊文件资源链接：https://api.luckylillia.com/api-343369371.md
- 上传私聊文件：https://api.luckylillia.com/api-227234065.md
- 上传闪传文件：https://api.luckylillia.com/api-317839399.md
- 下载闪传文件：https://api.luckylillia.com/api-317850249.md
- 获取闪传文件详情：https://api.luckylillia.com/api-317884181.md
- 下载文件到缓存目录：https://api.luckylillia.com/api-156943324.md
- 重新分享闪传文件：https://api.luckylillia.com/api-427472768.md

### 系统相关
- 获取登录号信息：https://api.luckylillia.com/api-147864132.md
- 获取版本信息：https://api.luckylillia.com/api-230654488.md
- bot状态：https://api.luckylillia.com/api-151572557.md
- 清理缓存：https://api.luckylillia.com/api-153826516.md
- 获取cookies：https://api.luckylillia.com/api-165659467.md
- 设置在线状态：https://api.luckylillia.com/api-226466249.md
- 重启：https://api.luckylillia.com/api-234347932.md
- 扫描二维码：https://api.luckylillia.com/api-394346126.md
- 获取登录号信息 Copy：https://api.luckylillia.com/api-439391979.md

### 其他
- 图片 OCR：https://api.luckylillia.com/api-227239205.md
- 获取图片rkey：https://api.luckylillia.com/api-318107442.md
- 获取推荐表情：https://api.luckylillia.com/api-324325097.md
- 获取收藏表情：https://api.luckylillia.com/api-227239885.md
- 发送Protobuf数据包：https://api.luckylillia.com/api-359521726.md

---

## 3. Schemas（数据结构）
- 消息段 MessageSegment：https://api.luckylillia.com/schema-189483990.md
- TextSegment：https://api.luckylillia.com/schema-189483991.md
- ImageSegment：https://api.luckylillia.com/schema-189483992.md
- VideoSegment：https://api.luckylillia.com/schema-189483993.md
- RecordSegment：https://api.luckylillia.com/schema-189483994.md
- FileSegment：https://api.luckylillia.com/schema-189483995.md
- FlashFileSegment：https://api.luckylillia.com/schema-189483996.md
- AtSegment：https://api.luckylillia.com/schema-189483997.md
- ReplySegment：https://api.luckylillia.com/schema-189483998.md
- JsonSegment：https://api.luckylillia.com/schema-189483999.md
- XmlSegment：https://api.luckylillia.com/schema-189484000.md
- FaceSegment：https://api.luckylillia.com/schema-189484001.md
- MfaceSegment：https://api.luckylillia.com/schema-189484002.md
- MarkdownSegment：https://api.luckylillia.com/schema-189484003.md
- NodeSegment：https://api.luckylillia.com/schema-189484004.md
- ForwardSegment：https://api.luckylillia.com/schema-189484005.md
- MusicSegment：https://api.luckylillia.com/schema-189484006.md
- PokeSegment：https://api.luckylillia.com/schema-189484007.md
- DiceSegment：https://api.luckylillia.com/schema-189484008.md
- RpsSegment：https://api.luckylillia.com/schema-189484009.md
- ContactSegment：https://api.luckylillia.com/schema-189484010.md
- ShakeSegment：https://api.luckylillia.com/schema-189484011.md
- KeyboardSegment：https://api.luckylillia.com/schema-189484012.md
- KeyboardButton：https://api.luckylillia.com/schema-189484013.md
- GroupUploadFile：https://api.luckylillia.com/schema-189483973.md
- FlashFile：https://api.luckylillia.com/schema-189483985.md
- MsgEmojiLike：https://api.luckylillia.com/schema-189483987.md
- MessageSender：https://api.luckylillia.com/schema-189483989.md
- MessageEvent：https://api.luckylillia.com/schema-189483988.md
- PokeEvent：https://api.luckylillia.com/schema-189483980.md
- PokeRecallEvent：https://api.luckylillia.com/schema-191565928.md
- FriendRecallNoticeEvent：https://api.luckylillia.com/schema-189483971.md
- FriendRequestEvent：https://api.luckylillia.com/schema-189483968.md
- FriendAddNoticeEvent：https://api.luckylillia.com/schema-189483970.md
- ProfileLikeEvent：https://api.luckylillia.com/schema-189483982.md
- GroupUploadNoticeEvent：https://api.luckylillia.com/schema-189483972.md
- GroupRequestEvent：https://api.luckylillia.com/schema-189483969.md
- GroupDismissEvent：https://api.luckylillia.com/schema-197450697.md
- GroupIncreaseEvent：https://api.luckylillia.com/schema-189483976.md
- GroupDecreaseEvent：https://api.luckylillia.com/schema-189483975.md
- GroupTitleEvent：https://api.luckylillia.com/schema-189483981.md
- GroupCardEvent：https://api.luckylillia.com/schema-189483979.md
- GroupMsgEmojiLikeEvent：https://api.luckylillia.com/schema-189483986.md
- GroupRecallNoticeEvent：https://api.luckylillia.com/schema-189483978.md
- GroupAdminNoticeEvent：https://api.luckylillia.com/schema-189483974.md
- GroupBanEvent：https://api.luckylillia.com/schema-189483977.md
- EssenceEvent：https://api.luckylillia.com/schema-189483983.md
- FlashFileEvent：https://api.luckylillia.com/schema-189483984.md
- HeartbeatEvent：https://api.luckylillia.com/schema-189483966.md
- LifeCycleEvent：https://api.luckylillia.com/schema-189483967.md
- FileEntity：https://api.luckylillia.com/schema-195512258.md
- FolderEntity：https://api.luckylillia.com/schema-195512345.md

---

> 本文档为本地整理索引，详细参数、返回值、示例请访问对应链接查看官方文档。
