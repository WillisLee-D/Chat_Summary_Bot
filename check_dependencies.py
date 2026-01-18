#!/usr/bin/env python3
"""
依赖检查脚本
用于验证项目所需的所有依赖是否已正确安装
"""

import sys

def check_dependency(module_name, version_attr='__version__'):
    """检查单个依赖"""
    try:
        module = __import__(module_name)
        if hasattr(module, version_attr):
            version = getattr(module, version_attr)
            return True, version
        else:
            return True, "unknown version"
    except ImportError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Error: {e}"

def main():
    """主函数"""
    print("=" * 60)
    print("Chat Summary Bot 依赖检查")
    print("=" * 60)

    # 定义需要检查的依赖
    dependencies = [
        # 基础依赖
        ("streamlit", "streamlit"),
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("python-dotenv", "dotenv"),
        ("sqlalchemy", "sqlalchemy"),
        ("alembic", "alembic"),

        # 微信相关
        ("itchat", "itchat"),

        # AI相关
        ("openai", "openai"),
        ("anthropic", "anthropic"),
        ("langchain", "langchain"),

        # 数据处理
        ("pandas", "pandas"),
        ("numpy", "numpy"),
        ("pydantic", "pydantic"),
        ("pydantic-settings", "pydantic_settings"),
        ("plotly", "plotly"),

        # 工具类
        ("requests", "requests"),
        ("python-dateutil", "dateutil"),
        ("loguru", "loguru"),
        ("PyYAML", "yaml"),

        # 开发依赖
        ("pytest", "pytest"),
        ("black", "black"),
        ("flake8", "flake8"),
    ]

    results = []
    all_passed = True

    for display_name, import_name in dependencies:
        success, version = check_dependency(import_name)
        status = "[PASS]" if success else "[FAIL]"
        results.append((display_name, status, version))
        if not success:
            all_passed = False

    # 打印结果
    print("\n依赖检查结果:")
    print("-" * 60)
    for name, status, version in results:
        print(f"{status:8} {name:20} {version}")
    print("-" * 60)

    if all_passed:
        print("SUCCESS: 所有依赖检查通过！")
        return 0
    else:
        print("ERROR: 部分依赖检查失败，请检查安装。")
        print("\n建议:")
        print("1. 确保在虚拟环境中操作")
        print("2. 运行: pip install -r requirements.txt")
        print("3. 如果仍有问题，尝试: pip install --upgrade pip")
        return 1

if __name__ == "__main__":
    sys.exit(main())