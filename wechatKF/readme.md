# 企业微信智能客服系统 (模块化版本)

一个基于企业微信客服API和Dify AI的智能客服系统，采用模块化架构设计，支持自动回复、上下文记忆和多媒体消息处理。

## 🚀 功能特性

- **智能对话**：集成Dify AI引擎，提供智能问答服务
- **上下文记忆**：自动管理conversation_id，支持多轮对话
- **消息处理**：支持文本、图片、语音、文件等多种消息类型
- **实时响应**：基于企业微信Webhook实时接收和回复消息
- **缓存优化**：使用Memcache提升性能和数据持久化
- **去重机制**：防止重复处理同一消息
- **对话管理**：支持重置对话上下文
- **模块化设计**：清晰的项目结构，便于维护和扩展

## 📋 系统架构

```
企业微信用户 → 企业微信客服 → Webhook → 本系统 → Dify AI → 智能回复
                    ↑                              ↓
                 Memcache缓存 ← ← ← ← ← ← ← ← ← ← ← ←
```

## 🛠️ 技术栈

- **Python 3.x**
- **Flask** - Web框架和蓝图模式
- **Memcached** - 缓存和状态管理
- **企业微信API** - 消息接收和发送
- **Dify API** - AI对话服务
- **PyCryptodome** - 消息加解密

## 📁 项目结构

```
wechatKF/
├── main.py                    # 主入口文件
├── config.ini                 # 配置文件
├── requirements.txt           # 依赖包列表
├── README.md                  # 项目文档
├── config/                    # 配置模块
│   ├── __init__.py
│   └── settings.py           # 配置管理
├── handlers/                  # 处理器模块
│   ├── __init__.py
│   └── webhook_handler.py    # Webhook处理器
├── services/                  # 服务模块
│   ├── __init__.py
│   ├── dify_service.py       # Dify API服务
│   ├── message_service.py    # 消息处理服务
│   └── wechat_service.py     # 企业微信API服务
└── utils/                     # 工具模块
    ├── __init__.py
    ├── cache.py              # 缓存管理
    ├── crypto.py             # 加密解密工具
    └── helpers.py            # 辅助函数
```

## 📦 安装部署

### 1. 环境要求

- Python 3.7+
- Memcached服务
- 企业微信应用
- Dify AI平台

### 2. 安装依赖

```bash
cd wechatKF
pip install -r requirements.txt
```

### 3. 配置文件

复制并修改 `config.ini` 文件：

```ini
[CONFIG]
# 企业微信配置
CORP_ID = your_corp_id
AGENT_ID = your_agent_id
CORP_SECRET = your_corp_secret
TOKEN = your_webhook_token
ENCODING_AES_KEY = your_encoding_aes_key

# Dify AI配置
DIFY_API_BASE = http://your-dify-server:port/v1
DIFY_API_KEY = your_dify_api_key

[MEMCACHE]
host = localhost
port = 11211
connect_timeout = 5
timeout = 5
```

### 4. 启动服务

```bash
python main.py
```

服务将在 `http://0.0.0.0:11850` 启动

## 🏗️ 模块说明

### 📂 config/ 配置模块

- **settings.py**: 统一的配置管理，支持多环境配置
  - 企业微信配置管理
  - Memcache配置管理
  - 缓存键名常量定义

### 📂 handlers/ 处理器模块

- **webhook_handler.py**: Flask蓝图，处理所有HTTP请求
  - Webhook消息接收
  - API接口路由
  - 请求验证和响应

### 📂 services/ 服务模块

- **dify_service.py**: Dify AI服务封装
  - conversation_id管理
  - AI对话接口调用
  - 上下文记忆功能

- **message_service.py**: 消息处理服务
  - 消息类型识别
  - 消息内容解析
  - 业务逻辑处理

- **wechat_service.py**: 企业微信API服务
  - access_token管理
  - 消息发送接口
  - 客服API调用

### 📂 utils/ 工具模块

- **cache.py**: 缓存管理工具
  - Memcache连接管理
  - 缓存操作封装
  - 键值管理

- **crypto.py**: 加密解密工具
  - 企业微信消息加解密
  - 签名验证
  - 安全处理

- **helpers.py**: 辅助函数
  - 时间格式化
  - 数据处理
  - 通用工具函数

## 🔄 工作流程

### 消息处理流程

1. **接收消息** → `handlers/webhook_handler.py`
2. **解密验证** → `utils/crypto.py`
3. **去重检查** → `utils/cache.py`
4. **消息解析** → `services/message_service.py`
5. **AI对话** → `services/dify_service.py`
6. **发送回复** → `services/wechat_service.py`

### 上下文管理

- **首次对话**：不带conversation_id调用Dify
- **后续对话**：使用缓存的conversation_id保持上下文
- **重置对话**：用户发送"重置"等关键词清空上下文

## 📡 API接口

### Webhook接口

- `GET/POST /webhook` - 企业微信消息接收入口

### 管理接口

- `GET /status` - 查看服务状态
- `POST /clear` - 清空缓存数据
- `GET /get_conversation?user_id={用户ID}` - 查询用户对话ID
- `POST /reset_conversation` - 重置用户对话上下文

## 💻 开发指南

### 扩展新功能

1. **添加新的服务模块**
   ```python
   # services/new_service.py
   class NewService:
       def __init__(self):
           self.config = config.WECHAT_CONFIG
   ```

2. **添加新的API路由**
   ```python
   # handlers/webhook_handler.py
   @webhook_bp.route('/new_endpoint', methods=['POST'])
   def new_endpoint():
       # 处理逻辑
       pass
   ```

3. **添加新的工具函数**
   ```python
   # utils/helpers.py
   def new_helper_function():
       # 工具函数
       pass
   ```

### 配置管理

所有配置统一在 `config/settings.py` 中管理：

```python
from config.settings import config

# 获取企业微信配置
wechat_config = config.WECHAT_CONFIG

# 获取缓存配置
memcache_config = config.MEMCACHE_CONFIG

# 获取缓存键
cache_keys = config.CACHE_KEYS
```

## 🎯 特殊指令

用户可以发送以下指令来控制对话：

- `重置` / `reset` / `重新开始` / `清空对话` - 重置对话上下文

## 🔍 日志监控

系统提供详细的日志输出，包括：

- ✅ 成功操作
- ❌ 错误信息  
- ⚠️ 警告提示
- 🔄 状态变更
- 💬 消息内容
- 📊 统计信息

## 🛡️ 安全特性

- **消息加密**：支持企业微信AES加密
- **签名验证**：验证webhook请求签名
- **去重处理**：防止重复消息处理
- **错误恢复**：完善的异常处理机制
- **模块隔离**：清晰的模块边界，降低安全风险

## 📈 性能优化

- **模块化设计**：按需加载，减少内存占用
- **连接池**：复用HTTP连接
- **缓存策略**：Memcache缓存热点数据
- **异步处理**：非阻塞消息处理
- **超时控制**：设置合理的请求超时

## 🔧 故障排除

### 常见问题

1. **模块导入错误**
   - 检查Python路径配置
   - 确认所有__init__.py文件存在

2. **配置文件找不到**
   - 检查config.ini文件位置
   - 确认配置文件格式正确

3. **服务启动失败**
   - 检查端口11850是否被占用
   - 查看控制台错误信息

## 🆚 版本对比

| 特性 | 单文件版本 | 模块化版本 |
|------|-----------|-----------|
| 代码结构 | 单一文件 | 模块化分层 |
| 维护性 | 较低 | 高 |
| 扩展性 | 较低 | 高 |
| 代码复用 | 较低 | 高 |
| 团队开发 | 困难 | 友好 |
| 测试便利性 | 较低 | 高 |

## 📄 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进项目。

## 📞 支持

如有问题，请通过以下方式联系：

- 提交 GitHub Issue
- 查看项目文档
- 联系开发团队

---

*最后更新：2025年1月12日*
