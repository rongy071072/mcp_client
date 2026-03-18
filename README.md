# MCP 客户端桥接器 (Python + uv)

这是一个基于 Python 使用 Model Context Protocol (MCP) SDK 和 FastAPI 开发的轻量级桥接服务。它作为服务管理和工具调用的中间层，专门为 Java 服务提供通过 **stdio** 和 **SSE** 与 MCP 服务端交互的能力。

## 核心功能
- **以服务为中心 (Service-Centric)**: 统一管理 MCP 服务配置及其运行状态。
- **自动化连接**: 服务启动时自动连接到配置文件中保存的所有 MCP 服务。
- **持久化配置**: 通过 API 添加、删除 MCP 服务端配置，并自动保存到 `servers.json`。
- **多协议支持**: 支持 `stdio`（本地子进程）和 `SSE`（远程 HTTP）。

## 快速入门

### 安装与运行
```bash
uv sync
uv run python main.py
```
默认监听地址：`http://localhost:8888`

## API 使用示例

### 1. 添加并持久化 MCP 服务 (stdio)
```bash
curl -X POST http://localhost:8888/servers/stdio \
     -H "Content-Type: application/json" \
     -d '{
       "name": "my-local-server",
       "command": "python",
       "args": ["path/to/server.py"]
     }'
```

### 2. 添加并持久化 MCP 服务 (SSE)
```bash
curl -X POST http://localhost:8888/servers/sse \
     -H "Content-Type: application/json" \
     -d '{
       "name": "my-remote-server",
       "url": "http://remote-mcp-server/sse"
     }'
```

### 3. 查看所有服务及其连接状态
```bash
curl -X GET http://localhost:8888/servers
```
返回示例：
```json
{
  "servers": [
    {
      "config": { "name": "my-local-server", "type": "stdio", ... },
      "is_connected": true
    }
  ]
}
```

### 4. 获取特定服务的工具列表
```bash
curl -X GET http://localhost:8888/servers/my-local-server/tools
```

### 5. 调用工具
```bash
curl -X POST http://localhost:8888/servers/my-local-server/call \
     -H "Content-Type: application/json" \
     -d '{
       "tool_name": "example_tool",
       "arguments": {"param1": "value"}
     }'
```

### 6. 删除服务配置
```bash
curl -X DELETE http://localhost:8888/servers/my-local-server
```

## 配置持久化
所有配置保存在 `servers.json` 中。启动时会自动加载并尝试连接。

## 许可证
MIT
