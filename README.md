# 幸运莉莉娅 QQ 机器人

本项目基于 OneBot 11 协议，实现了基础的群聊消息监听与自动回复。

## 功能
- 监听群聊消息
- 自动回复指定内容

## 使用方法
1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 启动机器人：
   ```bash
   python src/main.py
   ```
3. 配置 OneBot 11 框架（如 go-cqhttp）将 HTTP 上报推送到本地 8080 端口。
4. 修改 `src/main.py` 中的 `ONEBOT_API_URL` 地址为你的实际 OneBot 11 HTTP API 地址。

## 目录结构
- src/main.py  主程序
- requirements.txt  依赖
- README.md  项目说明

## 扩展
如需扩展命令处理、更多事件监听等，可在 `src/main.py` 基础上进行开发。
