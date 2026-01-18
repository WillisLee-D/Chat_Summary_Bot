"""Windows终端二维码显示修复方案"""

import sys
import os
import time
import platform
import subprocess
from datetime import datetime

def detect_windows_terminal():
    """检测Windows终端类型"""
    print("🔍 检测Windows终端环境...")

    system = platform.system()
    print(f"  操作系统: {system}")
    print(f"  版本: {platform.version()}")

    # 检测终端类型
    terminal_info = {
        "is_windows": system == "Windows",
        "is_cmd": "cmd.exe" in os.environ.get("COMSPEC", ""),
        "is_powershell": "powershell" in os.environ.get("SHELL", "").lower() or "powershell" in os.environ.get("TERM_PROGRAM", "").lower(),
        "is_wt": "WindowsTerminal" in os.environ.get("WT_SESSION", ""),
        "is_vscode": "VSCODE" in os.environ,
        "encoding": sys.stdout.encoding
    }

    print(f"  终端编码: {terminal_info['encoding']}")

    if terminal_info['is_cmd']:
        print("  终端类型: CMD命令提示符")
    elif terminal_info['is_powershell']:
        print("  终端类型: PowerShell")
    elif terminal_info['is_wt']:
        print("  终端类型: Windows Terminal")
    elif terminal_info['is_vscode']:
        print("  终端类型: VS Code集成终端")
    else:
        print("  终端类型: 未知")

    return terminal_info

def test_ansi_support():
    """测试ANSI转义序列支持"""
    print("\n🔧 测试ANSI支持...")

    tests = [
        ("颜色", "\033[92m绿色文本\033[0m"),
        ("加粗", "\033[1m加粗文本\033[0m"),
        ("下划线", "\033[4m下划线文本\033[0m"),
        ("背景色", "\033[43m黄色背景\033[0m"),
    ]

    for test_name, test_code in tests:
        print(f"  {test_name}: ", end="")
        try:
            print(test_code, end="")
            time.sleep(0.5)
            print(" ✅")
        except:
            print(" ❌")

    # 测试光标移动
    print("  光标移动: 测试中...", end="")
    try:
        time.sleep(1)
        print("\r\033[K光标移动测试完成 ✅", end="")
        time.sleep(0.5)
        print()
        return True
    except:
        print("\r光标移动测试失败 ❌")
        return False

def generate_qr_code(url, filename=None):
    """生成二维码图片"""
    print(f"\n🔄 生成二维码...")
    print(f"  链接: {url}")

    try:
        import qrcode
        from PIL import Image

        # 创建二维码
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)

        # 生成文件名
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"wechat_qr_{timestamp}.png"

        # 保存图片
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filename)

        abs_path = os.path.abspath(filename)
        print(f"  ✅ 二维码已保存: {filename}")
        print(f"  📍 完整路径: {abs_path}")

        return abs_path

    except ImportError as e:
        print(f"  ❌ 缺少依赖库: {e}")
        print("  🔧 安装命令: pip install qrcode[pil]")
        return None
    except Exception as e:
        print(f"  ❌ 生成二维码失败: {e}")
        return None

def open_qr_code_file(filepath):
    """打开二维码图片文件"""
    print(f"\n🖼️  打开二维码图片...")

    if not os.path.exists(filepath):
        print(f"  ❌ 文件不存在: {filepath}")
        return False

    try:
        if platform.system() == "Windows":
            # Windows系统
            os.startfile(filepath)
            print(f"  ✅ 已使用默认程序打开: {filepath}")
        elif platform.system() == "Darwin":
            # macOS
            subprocess.run(["open", filepath])
            print(f"  ✅ 已打开: {filepath}")
        else:
            # Linux
            subprocess.run(["xdg-open", filepath])
            print(f"  ✅ 已打开: {filepath}")
        return True
    except Exception as e:
        print(f"  ❌ 打开文件失败: {e}")
        print(f"  💡 请手动打开: {filepath}")
        return False

def display_terminal_qr(url):
    """在终端显示二维码（文本版）"""
    print(f"\n🖥️  终端文本二维码:")
    print("=" * 40)
    print(f"微信登录链接:")
    print(f"{url}")
    print("=" * 40)
    print("💡 复制链接到二维码生成工具扫描")

def create_html_qr(url):
    """创建HTML二维码页面"""
    print(f"\n🌐 创建HTML二维码页面...")

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>微信登录二维码</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 50px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 500px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
        }}
        .qr-container {{
            margin: 20px 0;
            padding: 20px;
            background: white;
            border: 1px solid #ddd;
            border-radius: 5px;
        }}
        .instructions {{
            text-align: left;
            margin-top: 20px;
            padding: 15px;
            background: #f9f9f9;
            border-radius: 5px;
        }}
        .step {{
            margin: 10px 0;
            padding-left: 20px;
        }}
        .url {{
            word-break: break-all;
            background: #f0f0f0;
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 微信登录二维码</h1>
        <p>请使用手机微信扫描二维码登录</p>

        <div class="qr-container">
            <!-- 这里需要JavaScript生成二维码 -->
            <div id="qrcode"></div>
        </div>

        <div class="url">
            <strong>登录链接:</strong><br>
            {url}
        </div>

        <div class="instructions">
            <h3>📱 登录步骤:</h3>
            <div class="step">1. 打开手机微信</div>
            <div class="step">2. 点击右上角"+" -> "扫一扫"</div>
            <div class="step">3. 扫描上面的二维码</div>
            <div class="step">4. 在手机上点击"登录"确认</div>
        </div>

        <p style="color: #666; margin-top: 20px;">
            生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </p>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/qrcode@1.5.3/build/qrcode.min.js"></script>
    <script>
        // 生成二维码
        QRCode.toCanvas(document.getElementById('qrcode'), '{url}', {{
            width: 200,
            margin: 1,
            color: {{
                dark: '#000000',
                light: '#FFFFFF'
            }}
        }}, function (error) {{
            if (error) console.error(error);
        }});
    </script>
</body>
</html>
"""

    html_file = "wechat_qr_login.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    abs_path = os.path.abspath(html_file)
    print(f"  ✅ HTML页面已创建: {html_file}")
    print(f"  📍 完整路径: {abs_path}")

    # 尝试在浏览器中打开
    try:
        import webbrowser
        webbrowser.open(f"file://{abs_path}")
        print(f"  🌐 已在浏览器中打开")
    except:
        print(f"  💡 请手动打开: {abs_path}")

    return abs_path

def windows_specific_fixes():
    """Windows特定修复"""
    print("\n🔧 Windows特定修复建议:")

    fixes = [
        ("修改终端编码", "chcp 65001", "设置终端为UTF-8编码"),
        ("使用Windows Terminal", "从Microsoft Store安装", "推荐使用Windows Terminal"),
        ("调整终端字体", "设置为'Consolas'或'Cascadia Code'", "支持更好的字符显示"),
        ("禁用快速编辑模式", "右键标题栏 -> 属性 -> 取消'快速编辑模式'", "避免误操作中断程序"),
    ]

    for i, (fix_name, command, description) in enumerate(fixes, 1):
        print(f"{i}. {fix_name}:")
        print(f"   命令: {command}")
        print(f"   说明: {description}")
        print()

def main():
    """主函数"""
    print("=" * 60)
    print("Windows终端二维码显示修复工具")
    print("=" * 60)

    # 检测环境
    terminal_info = detect_windows_terminal()

    if not terminal_info['is_windows']:
        print("\n⚠️  检测到非Windows系统，部分功能可能不适用")

    # 测试ANSI支持
    ansi_supported = test_ansi_support()

    # 生成测试二维码
    test_url = "https://login.weixin.qq.com/l/test_uuid_123456"

    print("\n" + "=" * 60)
    print("二维码显示方案测试")
    print("=" * 60)

    # 方案1: 图片文件
    print("\n📋 方案1: 二维码图片文件")
    qr_file = generate_qr_code(test_url, "test_qr_windows.png")
    if qr_file:
        open_qr_code_file(qr_file)

    # 方案2: HTML页面
    print("\n📋 方案2: HTML二维码页面")
    html_file = create_html_qr(test_url)

    # 方案3: 终端文本
    print("\n📋 方案3: 终端文本显示")
    display_terminal_qr(test_url)

    # Windows特定建议
    if terminal_info['is_windows']:
        windows_specific_fixes()

    print("\n" + "=" * 60)
    print("修复建议总结")
    print("=" * 60)

    recommendations = []

    if not ansi_supported:
        recommendations.append("终端不支持ANSI转义序列，建议使用二维码图片文件")

    if terminal_info['encoding'] and 'utf' not in terminal_info['encoding'].lower():
        recommendations.append(f"终端编码为{terminal_info['encoding']}，建议设置为UTF-8")

    if terminal_info['is_cmd']:
        recommendations.append("使用CMD命令提示符，建议升级到Windows Terminal")

    if recommendations:
        print("📝 检测到以下问题:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
    else:
        print("✅ 终端环境正常")

    print("\n💡 最佳实践:")
    print("1. 使用二维码图片文件方案（最稳定）")
    print("2. 在Windows上使用Windows Terminal")
    print("3. 确保终端编码为UTF-8")
    print("4. 使用固定版本的itchat库")

    print("\n🔧 立即修复命令:")
    print("1. 设置UTF-8编码: chcp 65001")
    print("2. 安装必要库: pip install qrcode[pil] itchat")
    print("3. 运行修复版登录: python fixed_wechat_login.py")

if __name__ == "__main__":
    main()