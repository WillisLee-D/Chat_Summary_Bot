#!/usr/bin/env python3
"""简化的DeepSeek配置测试脚本"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings


def test_deepseek_config():
    """测试DeepSeek配置"""
    print("=" * 60)
    print("DeepSeek Configuration Test")
    print("=" * 60)
    print()

    # 检查配置
    print("1. Check AI Provider Configuration:")
    print(f"   AI_PROVIDER: {settings.AI_PROVIDER}")

    if settings.AI_PROVIDER == "deepseek":
        print("   [OK] AI provider is set to deepseek")
    else:
        print(f"   [WARN] AI provider is {settings.AI_PROVIDER}, not deepseek")
        print("   Please set in .env file: AI_PROVIDER=deepseek")

    print()

    # 检查DeepSeek配置
    print("2. Check DeepSeek API Key:")
    if settings.DEEPSEEK_API_KEY and settings.DEEPSEEK_API_KEY != "your_deepseek_api_key_here":
        masked_key = settings.DEEPSEEK_API_KEY[:8] + "..." + settings.DEEPSEEK_API_KEY[-4:] if len(settings.DEEPSEEK_API_KEY) > 12 else "***"
        print(f"   [OK] DeepSeek API key configured: {masked_key}")
    else:
        print("   [ERROR] DeepSeek API key not configured or using default value")
        print("   Please set in .env file: DEEPSEEK_API_KEY=your_actual_api_key")

    print()

    print("3. Check DeepSeek Model Configuration:")
    print(f"   DEEPSEEK_MODEL: {settings.DEEPSEEK_MODEL}")
    if settings.DEEPSEEK_MODEL in ["deepseek-chat", "deepseek-coder"]:
        print(f"   [OK] Model configured correctly: {settings.DEEPSEEK_MODEL}")
    else:
        print(f"   [WARN] Model configuration may be incorrect: {settings.DEEPSEEK_MODEL}")
        print("   Suggested: deepseek-chat or deepseek-coder")

    print()

    print("4. Check DeepSeek API URL:")
    print(f"   DEEPSEEK_BASE_URL: {settings.DEEPSEEK_BASE_URL}")
    if settings.DEEPSEEK_BASE_URL.startswith("https://"):
        print("   [OK] API URL format is correct")
    else:
        print("   [WARN] API URL format may be incorrect")

    print()

    # 测试API连接
    print("5. Test DeepSeek API Connection:")
    try:
        import openai

        client = openai.OpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL
        )

        # 测试列出模型
        models = client.models.list()
        model_names = [model.id for model in models.data]

        print("   [OK] API connection successful")
        print(f"   Available models: {len(model_names)}")

        # 检查是否包含配置的模型
        if settings.DEEPSEEK_MODEL in model_names:
            print(f"   [OK] Configured model is available: {settings.DEEPSEEK_MODEL}")
        else:
            print(f"   [WARN] Configured model may not be available: {settings.DEEPSEEK_MODEL}")
            print(f"   Available models: {', '.join(model_names[:5])}...")

    except Exception as e:
        print(f"   [ERROR] API connection failed: {e}")
        print("   Possible reasons:")
        print("   - Invalid API key")
        print("   - Network connection issue")
        print("   - DeepSeek service temporarily unavailable")

    print()
    print("=" * 60)
    print("Test Completed")
    print("=" * 60)

    # 给出建议
    print("\nRecommendations:")

    issues = []
    if settings.AI_PROVIDER != "deepseek":
        issues.append("Set AI_PROVIDER=deepseek")

    if not settings.DEEPSEEK_API_KEY or settings.DEEPSEEK_API_KEY == "your_deepseek_api_key_here":
        issues.append("Configure DEEPSEEK_API_KEY with your actual API key")

    if issues:
        print("Issues to resolve:")
        for issue in issues:
            print(f"  - {issue}")
        print("\nAfter editing .env file, restart the system:")
        print("  python run.py all")
    else:
        print("[OK] All configuration checks passed!")
        print("System is ready to use DeepSeek as AI service provider.")


def main():
    """Main function"""
    print("DeepSeek Configuration Test Tool")
    print("This tool checks if DeepSeek related configurations are correct.")
    print()

    test_deepseek_config()


if __name__ == "__main__":
    main()