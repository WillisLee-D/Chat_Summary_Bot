# ITSM 微信机器人系统

## 项目概述
这是一个完整的ITSM微信机器人系统，旨在通过微信群聊自动化处理客户的故障反馈、变更请求，并在ITSM系统中创建相应的工单。系统还提供对话历史分析和月度报告生成功能。

## 核心功能

### 1. 微信消息处理
- 接收客户群微信消息
- 识别@机器人的消息并进行处理
- 发送故障通知和状态更新给客户
- 支持文本、图片、文件等多种消息类型

### 2. 故障反馈处理
- 接收客户故障报告
- 自动创建故障工单
- 通知客户工单创建状态
- 跟踪故障处理进度

### 3. 变更请求处理
- 从群聊对话中提取变更要素
- 进行初步风险评估
- 引导客户补充缺失信息
- 在ITSM系统中创建变更工单

### 4. 对话历史分析
- 存储所有微信对话历史
- 分析对话趋势和模式
- 生成月度工作报告
- 提供历史查询功能

### 5. 管理界面
- Streamlit Web界面进行系统监控
- 对话历史查看和搜索
- 工单创建记录管理
- 系统配置和报告生成

## 技术架构

### 系统架构
```
ITSM_WeChat_Bot/
├── app.py                    # 主应用入口（Streamlit界面）
├── wechat_bot.py            # 微信机器人主程序
├── requirements.txt          # Python依赖包
├── config.py                # 配置文件
├── .env                     # 环境变量
├── src/
│   ├── wechat/              # 微信相关功能
│   ├── itsm/                # ITSM集成
│   ├── ai/                  # AI处理模块
│   ├── database/            # 数据库
│   ├── notification/        # 通知模块
│   └── utils/               # 工具函数
├── data/                    # 数据存储
├── templates/               # 通知模板
└── tests/                   # 测试文件
```

### 技术栈
- **后端框架**: Python + FastAPI/Streamlit
- **微信接入**: itchat/wxpy 或 企业微信API
- **AI处理**: OpenAI GPT API / Claude API / 本地大模型
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **前端界面**: Streamlit
- **部署**: Docker + 云服务器

## 变更请求处理逻辑 (SOP)

### 1. 识别变更意图
判断客户是否在请求对现有 IT 环境做任何"增加、修改、删除"的操作。

### 2. 要素提取
- **变更对象**: 哪台服务器、哪个应用、哪个群组？
- **变更内容**: 具体要做什么操作？
- **变更时间**: 是"现在立即"还是"预约时间"？

### 3. 风险初评
- 识别是否为"高风险操作"（如：生产环境数据库删改、核心业务重启）
- 如果是高风险，必须在回复中增加风险提示

### 4. 缺失补全
如果客户描述模糊（例如只说"帮我重启一下"），AI必须追问具体的服务器编号或业务名称。

## 系统规则
- 严禁在未确认具体对象的情况下确认变更
- 对于涉及"删除"、"清空"、"迁移"的操作，回复语气需格外谨慎，必须要求客户进行二次确认
- 所有变更请求必须在ITSM系统中形成正式记录
- 故障通知必须及时、准确，包含工单编号和处理进度

## 开发计划

### 第一阶段：基础架构搭建
1. 项目结构初始化
2. 微信机器人基础功能
3. 数据库设计实现
4. Streamlit管理界面

### 第二阶段：核心功能实现
1. 故障反馈处理流程
2. 变更请求AI处理
3. ITSM工单创建接口
4. 通知系统实现

### 第三阶段：高级功能
1. 对话历史分析
2. 月度报告生成
3. 系统优化和测试
4. 部署上线

## 配置要求
- Python 3.8+
- 微信账号（用于机器人登录）
- ITSM系统API访问权限
- AI模型API密钥（OpenAI/Claude等）

## 快速开始

### 1. 环境准备
```bash
# 克隆项目
git clone <项目地址>
cd ITSM_WeChat_Bot

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，配置以下信息：
# - OpenAI API Key 或 Claude API Key
# - ITSM系统API配置
# - 微信相关配置
```

### 3. 初始化数据库
```bash
python run.py init
```

### 4. 启动系统

#### 方式一：启动Web管理界面
```bash
python run.py web
# 访问 http://localhost:8501
```

#### 方式二：启动微信机器人
```bash
python run.py bot
# 扫描二维码登录微信
```

#### 方式三：同时启动所有组件
```bash
python run.py all
```

#### 方式四：查看系统状态
```bash
python run.py status
```

### 5. 使用流程
1. 启动微信机器人并登录微信
2. 将机器人拉入客户服务微信群
3. 客户在群中@机器人提出需求
4. 系统自动分析消息并创建工单
5. 通过Web界面监控处理进度
6. 系统自动生成月度报告

## 详细使用说明

### 微信机器人使用
1. **登录微信**: 运行机器人后扫描二维码登录
2. **群组管理**: 将机器人拉入需要监控的微信群
3. **消息处理**: 机器人会自动处理@它的消息
4. **通知发送**: 系统可以通过机器人发送通知

### Web管理界面功能
1. **仪表盘**: 查看系统整体状态和统计数据
2. **消息管理**: 查看和处理所有微信消息
3. **工单管理**: 管理ITSM工单的创建和跟踪
4. **变更管理**: 处理变更请求和风险评估
5. **统计分析**: 查看各种统计图表和报告
6. **系统配置**: 配置各项系统参数

### AI处理流程
1. **意图识别**: 判断消息是故障、变更还是咨询
2. **要素提取**: 从自然语言中提取结构化信息
3. **风险评估**: 对变更请求进行风险评估
4. **交互引导**: 自动追问缺失信息
5. **报告生成**: 分析历史数据生成报告

## 配置说明

### 环境变量配置 (.env)
```ini
# AI配置
# 选择AI服务提供商: openai, claude, deepseek, local
AI_PROVIDER=openai

# OpenAI配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# Claude配置
# CLAUDE_API_KEY=your_claude_api_key_here
# CLAUDE_MODEL=claude-3-haiku-20240307

# DeepSeek配置（推荐，性价比高）
# DEEPSEEK_API_KEY=your_deepseek_api_key_here
# DEEPSEEK_MODEL=deepseek-chat
# DEEPSEEK_BASE_URL=https://api.deepseek.com

# ITSM配置
ITSM_SYSTEM=servicenow
ITSM_API_URL=https://your-instance.service-now.com/api
ITSM_API_KEY=your_api_key_here

# 微信配置
WECHAT_AUTO_LOGIN=true
WECHAT_HOT_RELOAD=true
```

### AI服务提供商选择

系统支持多种AI服务提供商：

1. **DeepSeek（推荐）**：
   - 性价比高，中文理解优秀
   - 配置简单，与OpenAI API兼容
   - 详细配置指南见 [DEEPSEEK_CONFIG.md](DEEPSEEK_CONFIG.md)

2. **OpenAI**：
   - 稳定性好，功能全面
   - 支持GPT-3.5/GPT-4等模型
   - 价格相对较高

3. **Claude**：
   - 上下文长度大（200K tokens）
   - 安全性好，遵循指令能力强
   - 需要单独申请API密钥

4. **本地模型**：
   - 数据隐私性好
   - 无需网络连接
   - 需要较强的硬件支持

### 自定义配置
- 修改 `config.py` 文件调整系统参数
- 修改 `src/ai/prompts.py` 调整AI提示词
- 修改 `templates/` 目录下的通知模板

## 故障排除

### 常见问题
1. **微信登录失败**: 检查网络连接，确认微信账号正常
2. **AI处理失败**: 检查API密钥配置，确认额度充足
3. **数据库连接失败**: 检查数据库文件权限和路径
4. **工单创建失败**: 检查ITSM系统API配置

### 日志查看
```bash
# 查看系统日志
tail -f logs/system.log

# 调试模式运行
DEBUG=true python run.py all
```

## 开发指南

### 项目结构
```
ITSM_WeChat_Bot/
├── app.py                    # Streamlit主界面
├── run.py                    # 启动脚本
├── config.py                # 配置文件
├── requirements.txt         # 依赖包
├── src/                     # 源代码
│   ├── wechat/             # 微信模块
│   ├── ai/                 # AI处理模块
│   ├── itsm/               # ITSM集成模块
│   ├── database/           # 数据库模块
│   ├── notification/       # 通知模块
│   └── utils/              # 工具函数
├── data/                   # 数据存储
├── templates/              # 模板文件
└── tests/                  # 测试文件
```

### 添加新功能
1. 在相应模块目录下创建新文件
2. 实现功能逻辑
3. 在配置文件中添加相关配置
4. 在Web界面中添加对应的页面
5. 编写测试用例

### API文档
- Web管理界面: http://localhost:8501
- REST API: 开发中
- 数据库API: 参考 `src/database/db_handler.py`

## 部署指南

### 快速部署
```bash
# 完整部署（推荐）
python deploy.py --all

# 或分步部署
python deploy.py --setup        # 设置环境
python deploy.py --install      # 安装依赖
python deploy.py --init-db      # 初始化数据库
python deploy.py --test         # 运行测试
python deploy.py --create-service  # 创建服务文件
python deploy.py --create-docker   # 创建Docker配置
```

### 部署方式

#### 1. 直接运行
```bash
# 启动所有组件
python run.py all

# 或分别启动
python run.py web    # Web管理界面 (http://localhost:8501)
python run.py bot    # 微信机器人
```

#### 2. 使用系统服务
根据操作系统使用相应的服务文件：
- **Linux**: `deployment/itsm-wechat-bot.service`
  ```bash
  sudo cp deployment/itsm-wechat-bot.service /etc/systemd/system/
  sudo systemctl enable itsm-wechat-bot.service
  sudo systemctl start itsm-wechat-bot.service
  ```

- **Windows**: `deployment/start_bot.bat`
  - 双击运行或设置为开机启动

- **macOS**: `deployment/com.itsm.wechatbot.plist`
  ```bash
  sudo cp deployment/com.itsm.wechatbot.plist /Library/LaunchDaemons/
  sudo launchctl load /Library/LaunchDaemons/com.itsm.wechatbot.plist
  ```

#### 3. 使用Docker
```bash
cd deployment
docker-compose build
docker-compose up -d
```

### 生产环境建议
1. **使用虚拟环境**: 避免依赖冲突
2. **配置反向代理**: 使用Nginx代理Web界面
3. **启用HTTPS**: 为Web界面配置SSL证书
4. **定期备份**: 备份 `data/` 目录
5. **监控日志**: 监控 `logs/` 目录下的日志文件
6. **设置防火墙**: 只开放必要端口

### 维护命令
```bash
# 查看系统状态
python run.py status

# 运行系统测试
python test_system.py

# 生成月度报告
python -c "from src.ai.report_generator import report_generator; report_generator.generate_monthly_report()"

# 备份数据
cp -r data/ data_backup_$(date +%Y%m%d)

# 查看日志
tail -f logs/itsm_bot_*.log
```

### 升级指南
1. 备份当前数据和配置
2. 拉取最新代码
3. 安装新的依赖
4. 运行数据库迁移（如有）
5. 重启服务

### 故障恢复
1. **数据库损坏**: 从备份恢复 `data/chat_history.db`
2. **配置错误**: 检查 `.env` 文件
3. **服务无法启动**: 查看 `logs/service.log`
4. **微信登录失败**: 检查网络和账号状态
5. **AI处理失败**: 检查API密钥和额度