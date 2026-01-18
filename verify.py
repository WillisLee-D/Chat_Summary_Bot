#!/usr/bin/env python3
"""系统验证脚本"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_python_version():
    """检查Python版本"""
    import platform
    version = platform.python_version()
    print(f"Python版本: {version}")

    major, minor, _ = map(int, version.split('.'))
    if major >= 3 and minor >= 8:
        print("[OK] Python版本符合要求")
        return True
    else:
        print("[ERROR] Python版本需要3.8或以上")
        return False

def check_dependencies():
    """检查依赖"""
    required_packages = [
        "streamlit",
        "fastapi",
        "sqlalchemy",
        "pandas",
        "openai",      # 支持OpenAI和DeepSeek
        "anthropic",
        "itchat",
        "requests"
    ]

    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"[OK] {package}")
        except ImportError:
            print(f"[ERROR] {package}")
            missing.append(package)

    if missing:
        print(f"\n缺少依赖包: {missing}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("\n[OK] 所有依赖包已安装")
        return True

def check_directory_structure():
    """检查目录结构"""
    required_dirs = [
        "src",
        "src/wechat",
        "src/ai",
        "src/itsm",
        "src/database",
        "src/utils",
        "data",
        "templates",
        "logs"
    ]

    missing = []
    for dir_name in required_dirs:
        dir_path = os.path.join(os.path.dirname(__file__), dir_name)
        if os.path.exists(dir_path):
            print(f"[OK] {dir_name}")
        else:
            print(f"[ERROR] {dir_name}")
            missing.append(dir_name)

    if missing:
        print(f"\n缺少目录: {missing}")
        return False
    else:
        print("\n[OK] 目录结构完整")
        return True

def check_config_files():
    """检查配置文件"""
    config_files = [
        ".env.example",
        "config.py",
        "requirements.txt",
        "readme.md"
    ]

    missing = []
    for file_name in config_files:
        file_path = os.path.join(os.path.dirname(__file__), file_name)
        if os.path.exists(file_path):
            print(f"[OK] {file_name}")
        else:
            print(f"[ERROR] {file_name}")
            missing.append(file_name)

    if missing:
        print(f"\n缺少配置文件: {missing}")
        return False
    else:
        print("\n[OK] 配置文件完整")
        return True

def main():
    """主函数"""
    print("=" * 60)
    print("ITSM微信机器人系统验证")
    print("=" * 60)
    print()

    checks = [
        ("Python版本", check_python_version),
        ("目录结构", check_directory_structure),
        ("配置文件", check_config_files),
        ("依赖包", check_dependencies)
    ]

    results = []
    for check_name, check_func in checks:
        print(f"\n检查: {check_name}")
        print("-" * 30)
        result = check_func()
        results.append((check_name, result))

    print("\n" + "=" * 60)
    print("验证结果")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for check_name, result in results:
        status = "[OK] 通过" if result else "[ERROR] 失败"
        print(f"{check_name:15} {status}")

    print(f"\n通过: {passed}/{total}")

    if passed == total:
        print("\n[SUCCESS] 系统验证通过！可以开始部署。")
        print("\n下一步:")
        print("1. 复制 .env.example 为 .env")
        print("2. 编辑 .env 文件配置API密钥")
        print("3. 运行: python deploy.py --setup")
        print("4. 运行: python deploy.py --install")
        print("5. 运行: python deploy.py --init-db")
    else:
        print("\n[WARNING] 系统验证失败，请解决上述问题。")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()