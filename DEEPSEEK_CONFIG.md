# DeepSeek AI 配置指南

## 概述

ITSM微信机器人系统现在支持使用DeepSeek作为AI服务提供商。DeepSeek提供了与OpenAI兼容的API接口，具有高性价比和优秀的性能。

## 配置步骤

### 1. 获取DeepSeek API密钥

1. 访问 [DeepSeek官网](https://www.deepseek.com/)
2. 注册账号并登录
3. 进入API管理页面
4. 创建新的API密钥
5. 复制API密钥备用

### 2. 配置环境变量

编辑 `.env` 文件，添加以下配置：

```ini
# AI配置
AI_PROVIDER=deepseek

# DeepSeek配置
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

### 3. 可用的DeepSeek模型

系统支持以下DeepSeek模型：

- **deepseek-chat**: 通用对话模型（推荐）
- **deepseek-coder**: 代码专用模型

### 4. 通过Web界面配置

也可以通过Web管理界面配置：

1. 启动系统：`python run.py web`
2. 访问 http://localhost:8501
3. 进入"系统配置" -> "AI配置"
4. 选择"deepseek"作为AI服务提供商
5. 输入DeepSeek API密钥
6. 选择模型（推荐使用 deepseek-chat）
7. 保存配置

## 费用说明

### DeepSeek定价

DeepSeek的定价相对OpenAI更加经济：

- **deepseek-chat**: 约 $0.14/1M tokens（输入），$0.28/1M tokens（输出）
- **deepseek-coder**: 约 $0.14/1M tokens（输入），$0.28/1M tokens（输出）

### 费用估算

对于ITSM微信机器人系统，典型使用场景：

- 每条消息分析：约 100-300 tokens
- 每月处理 1000 条消息：约 200,000 tokens
- 月费用：约 $0.03 - $0.08

## 性能对比

| 特性 | DeepSeek | OpenAI GPT-3.5 | Claude Haiku |
|------|----------|----------------|--------------|
| 中文理解 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 代码能力 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 响应速度 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 价格 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 上下文长度 | 128K | 16K | 200K |

## 故障排除

### 常见问题

1. **API密钥无效**
   - 检查API密钥是否正确
   - 确认API密钥是否有足够的额度
   - 检查网络连接是否正常

2. **模型不可用**
   - 确认模型名称拼写正确
   - 检查DeepSeek服务状态
   - 尝试切换模型

3. **响应速度慢**
   - 检查网络连接
   - 减少请求的token数量
   - 考虑使用缓存

4. **中文理解不佳**
   - 确保系统提示词使用中文
   - 调整temperature参数（建议0.3-0.7）
   - 提供更明确的上下文

### 调试方法

1. 查看日志文件：`logs/itsm_bot_*.log`
2. 启用调试模式：在 `.env` 中设置 `DEBUG=true`
3. 测试API连接：
   ```bash
   python -c "import openai; client = openai.OpenAI(api_key='your_key', base_url='https://api.deepseek.com'); print(client.models.list())"
   ```

## 最佳实践

### 1. 提示词优化

DeepSeek对中文提示词响应良好，建议：

```python
# 使用清晰的中文提示词
SYSTEM_ROLE = """你是一名专业的ITIL流程专家..."""

# 明确指定输出格式
"请以JSON格式回复，包含以下字段：..."
```

### 2. 参数调优

推荐参数设置：
- `temperature`: 0.3（更确定性）到 0.7（更有创造性）
- `max_tokens`: 1000（足够处理大多数请求）
- 启用流式响应（如果需要）

### 3. 错误处理

```python
try:
    response = client.chat.completions.create(...)
except openai.APIError as e:
    # 处理API错误
    logger.error(f"DeepSeek API错误: {e}")
except Exception as e:
    # 处理其他错误
    logger.error(f"未知错误: {e}")
```

### 4. 监控和日志

- 监控API使用量
- 记录请求和响应时间
- 设置使用量告警
- 定期检查费用

## 迁移指南

### 从OpenAI迁移到DeepSeek

1. **备份当前配置**
   ```bash
   cp .env .env.backup
   ```

2. **更新配置**
   ```ini
   # 从
   AI_PROVIDER=openai
   OPENAI_API_KEY=sk-...

   # 到
   AI_PROVIDER=deepseek
   DEEPSEEK_API_KEY=your_deepseek_key
   ```

3. **测试功能**
   ```bash
   python test_system.py
   ```

4. **监控性能**
   - 比较响应时间
   - 检查回答质量
   - 监控费用变化

### 从Claude迁移到DeepSeek

1. **更新提示词格式**
   - Claude使用不同的消息格式
   - DeepSeek使用OpenAI兼容格式
   - 系统会自动处理格式转换

2. **调整参数**
   - Claude和DeepSeek的参数略有不同
   - 可能需要调整temperature和max_tokens

## 技术支持

- DeepSeek官方文档：https://platform.deepseek.com/api-docs/
- 问题反馈：通过DeepSeek控制台提交工单
- 社区支持：DeepSeek开发者社区

## 更新日志

### v1.0.0
- 首次集成DeepSeek支持
- 支持deepseek-chat和deepseek-coder模型
- 提供完整的配置指南
- 添加故障排除文档