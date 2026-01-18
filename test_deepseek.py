#!/usr/bin/env python3
"""DeepSeek配置测试脚本"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings


def test_deepseek_config():
    """测试DeepSeek配置"""
    print("=" * 60)
    print("DeepSeek配置测试")
    print("=" * 60)
    print()

    # 检查配置
    print("1. 检查AI提供商配置:")
    print(f"   AI_PROVIDER: {settings.AI_PROVIDER}")

    if settings.AI_PROVIDER == "deepseek":
        print("   [OK] AI提供商已设置为deepseek")
    else:
        print(f"   [WARN] AI提供商为 {settings.AI_PROVIDER}，不是deepseek")
        print("   请在 .env 文件中设置: AI_PROVIDER=deepseek")

    print()

    # 检查DeepSeek配置
    print("2. 检查DeepSeek API密钥:")
    if settings.DEEPSEEK_API_KEY:
        masked_key = settings.DEEPSEEK_API_KEY[:8] + "..." + settings.DEEPSEEK_API_KEY[-4:] if len(settings.DEEPSEEK_API_KEY) > 12 else "***"
        print(f"   [OK] DeepSeek API密钥已配置: {masked_key}")
    else:
        print("   [ERROR] DeepSeek API密钥未配置")
        print("   请在 .env 文件中设置: DEEPSEEK_API_KEY=your_api_key_here")

    print()

    print("3. 检查DeepSeek模型配置:")
    print(f"   DEEPSEEK_MODEL: {settings.DEEPSEEK_MODEL}")
    if settings.DEEPSEEK_MODEL in ["deepseek-chat", "deepseek-coder"]:
        print(f"   [OK] 模型配置正确: {settings.DEEPSEEK_MODEL}")
    else:
        print(f"   [WARN]  模型配置可能不正确: {settings.DEEPSEEK_MODEL}")
        print("   建议使用: deepseek-chat 或 deepseek-coder")

    print()

    print("4. 检查DeepSeek API地址:")
    print(f"   DEEPSEEK_BASE_URL: {settings.DEEPSEEK_BASE_URL}")
    if settings.DEEPSEEK_BASE_URL.startswith("https://"):
        print("   [OK] API地址格式正确")
    else:
        print("   [WARN]  API地址格式可能不正确")

    print()

    # 测试API连接
    print("5. 测试DeepSeek API连接:")
    try:
        import openai

        client = openai.OpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL
        )

        # 测试列出模型
        models = client.models.list()
        model_names = [model.id for model in models.data]

        print("   [OK] API连接成功")
        print(f"   可用模型数量: {len(model_names)}")

        # 检查是否包含配置的模型
        if settings.DEEPSEEK_MODEL in model_names:
            print(f"   [OK] 配置的模型可用: {settings.DEEPSEEK_MODEL}")
        else:
            print(f"   [WARN]  配置的模型可能不可用: {settings.DEEPSEEK_MODEL}")
            print(f"   可用模型: {', '.join(model_names[:5])}...")

    except Exception as e:
        print(f"   [ERROR] API连接失败: {e}")
        print("   可能的原因:")
        print("   - API密钥无效")
        print("   - 网络连接问题")
        print("   - DeepSeek服务暂时不可用")

    print()

    # 测试消息处理
    print("6. 测试消息处理功能:")
    try:
        from src.ai.message_analyzer import message_analyzer

        # 检查AI分析器是否使用DeepSeek
        if hasattr(message_analyzer, 'ai_provider'):
            print(f"   AI分析器提供商: {message_analyzer.ai_provider}")

            if message_analyzer.ai_provider == "deepseek":
                print("   [OK] AI分析器已配置为使用DeepSeek")

                # 测试简单的意图识别
                test_message = "服务器需要重启一下"
                print(f"   测试消息: '{test_message}'")

                try:
                    result = message_analyzer.analyze_intent(test_message)
                    print(f"   分析结果: {result.get('intent', '未知')}")
                    print("   [OK] 消息分析功能正常")
                except Exception as e:
                    print(f"   [ERROR] 消息分析失败: {e}")
            else:
                print(f"   [WARN]  AI分析器使用 {message_analyzer.ai_provider}，不是deepseek")
                print("   需要重启系统或重新加载配置")
        else:
            print("   [WARN]  无法获取AI分析器配置")

    except Exception as e:
        print(f"   [ERROR] 测试消息处理失败: {e}")

    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)

    # 给出建议
    print("\n建议:")

    issues = []
    if settings.AI_PROVIDER != "deepseek":
        issues.append("设置 AI_PROVIDER=deepseek")

    if not settings.DEEPSEEK_API_KEY:
        issues.append("配置 DEEPSEEK_API_KEY")

    if issues:
        print("需要解决的问题:")
        for issue in issues:
            print(f"  - {issue}")
        print("\n编辑 .env 文件后，重启系统生效:")
        print("  python run.py all")
    else:
        print("[OK] 所有配置检查通过！")
        print("系统已准备好使用DeepSeek作为AI服务提供商。")


def main():
    """主函数"""
    print("DeepSeek配置测试工具")
    print("此工具将检查DeepSeek相关配置是否正确。")
    print()

    test_deepseek_config()


if __name__ == "__main__":
    main()