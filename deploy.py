#!/usr/bin/env python3
"""ITSM微信机器人部署脚本"""

import sys
import os
import shutil
import subprocess
import platform
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.logger import setup_logger, log_info, log_error, log_warning


class DeploymentManager:
    """部署管理器"""

    def __init__(self):
        self.logger = setup_logger("deployment")
        self.project_root = Path(__file__).parent
        self.deployment_dir = self.project_root / "deployment"
        self.config_dir = self.project_root / "config"

    def setup_environment(self) -> bool:
        """设置环境"""
        try:
            self.logger.info("开始设置部署环境...")

            # 创建必要的目录
            directories = [
                "logs",
                "data",
                "data/reports",
                "templates",
                "config",
                "deployment"
            ]

            for dir_name in directories:
                dir_path = self.project_root / dir_name
                dir_path.mkdir(exist_ok=True, parents=True)
                self.logger.info(f"创建目录: {dir_path}")

            # 检查配置文件
            env_example = self.project_root / ".env.example"
            env_file = self.project_root / ".env"

            if not env_file.exists() and env_example.exists():
                shutil.copy(env_example, env_file)
                self.logger.info(f"创建配置文件: {env_file}")
                self.logger.warning("请编辑 .env 文件配置必要的参数")

            # 检查数据库
            db_file = self.project_root / "data" / "chat_history.db"
            if not db_file.exists():
                self.logger.info("数据库文件不存在，将在首次运行时创建")

            self.logger.info("环境设置完成")
            return True

        except Exception as e:
            self.logger.error(f"环境设置失败: {e}")
            return False

    def install_dependencies(self) -> bool:
        """安装依赖"""
        try:
            self.logger.info("开始安装依赖...")

            requirements_file = self.project_root / "requirements.txt"
            if not requirements_file.exists():
                self.logger.error(f"依赖文件不存在: {requirements_file}")
                return False

            # 检查Python版本
            python_version = platform.python_version()
            self.logger.info(f"Python版本: {python_version}")

            # 安装依赖
            cmd = [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
            self.logger.info(f"执行命令: {' '.join(cmd)}")

            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.info("依赖安装成功")
                self.logger.debug(result.stdout)
                return True
            else:
                self.logger.error("依赖安装失败")
                self.logger.error(result.stderr)
                return False

        except Exception as e:
            self.logger.error(f"安装依赖失败: {e}")
            return False

    def initialize_database(self) -> bool:
        """初始化数据库"""
        try:
            self.logger.info("开始初始化数据库...")

            # 运行数据库初始化
            cmd = [sys.executable, "run.py", "init"]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                self.logger.info("数据库初始化成功")
                return True
            else:
                self.logger.error("数据库初始化失败")
                self.logger.error(result.stderr)
                return False

        except Exception as e:
            self.logger.error(f"数据库初始化失败: {e}")
            return False

    def run_tests(self) -> bool:
        """运行测试"""
        try:
            self.logger.info("开始运行系统测试...")

            cmd = [sys.executable, "test_system.py"]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                self.logger.info("系统测试通过")
                self.logger.debug(result.stdout)
                return True
            else:
                self.logger.warning("系统测试失败或部分失败")
                self.logger.warning(result.stdout)
                return False  # 测试失败不阻止部署，但给出警告

        except Exception as e:
            self.logger.error(f"运行测试失败: {e}")
            return False

    def create_service_files(self, os_type: str = None) -> bool:
        """创建服务文件"""
        try:
            if os_type is None:
                os_type = platform.system().lower()

            self.logger.info(f"为 {os_type} 创建服务文件...")

            if os_type == "linux":
                return self._create_linux_service()
            elif os_type == "windows":
                return self._create_windows_service()
            elif os_type == "darwin":  # macOS
                return self._create_macos_service()
            else:
                self.logger.warning(f"不支持的操作系统: {os_type}")
                return False

        except Exception as e:
            self.logger.error(f"创建服务文件失败: {e}")
            return False

    def _create_linux_service(self) -> bool:
        """创建Linux服务"""
        try:
            service_content = f"""[Unit]
Description=ITSM WeChat Bot Service
After=network.target

[Service]
Type=simple
User={os.getlogin()}
WorkingDirectory={self.project_root}
ExecStart={sys.executable} {self.project_root}/run.py all
Restart=on-failure
RestartSec=10
StandardOutput=append:{self.project_root}/logs/service.log
StandardError=append:{self.project_root}/logs/service_error.log

[Install]
WantedBy=multi-user.target
"""

            service_file = self.deployment_dir / "itsm-wechat-bot.service"
            service_file.parent.mkdir(exist_ok=True)

            with open(service_file, "w") as f:
                f.write(service_content)

            self.logger.info(f"Linux服务文件已创建: {service_file}")
            self.logger.info("安装命令: sudo cp deployment/itsm-wechat-bot.service /etc/systemd/system/")
            self.logger.info("启用命令: sudo systemctl enable itsm-wechat-bot.service")
            self.logger.info("启动命令: sudo systemctl start itsm-wechat-bot.service")

            return True

        except Exception as e:
            self.logger.error(f"创建Linux服务失败: {e}")
            return False

    def _create_windows_service(self) -> bool:
        """创建Windows服务"""
        try:
            batch_content = f"""@echo off
echo ITSM WeChat Bot Service
echo ========================

cd /d "{self.project_root}"
"{sys.executable}" run.py all

pause
"""

            batch_file = self.deployment_dir / "start_bot.bat"
            batch_file.parent.mkdir(exist_ok=True)

            with open(batch_file, "w") as f:
                f.write(batch_content)

            # 创建PowerShell脚本
            ps_content = f"""# ITSM WeChat Bot Service - PowerShell Script
$currentDir = "{self.project_root}"
Set-Location $currentDir

Write-Host "启动ITSM微信机器人..." -ForegroundColor Green
python run.py all

Write-Host "服务已启动" -ForegroundColor Green
"""

            ps_file = self.deployment_dir / "start_bot.ps1"
            with open(ps_file, "w") as f:
                f.write(ps_content)

            self.logger.info(f"Windows启动脚本已创建:")
            self.logger.info(f"  - Batch文件: {batch_file}")
            self.logger.info(f"  - PowerShell文件: {ps_file}")

            return True

        except Exception as e:
            self.logger.error(f"创建Windows服务失败: {e}")
            return False

    def _create_macos_service(self) -> bool:
        """创建macOS服务"""
        try:
            plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.itsm.wechatbot</string>
    <key>ProgramArguments</key>
    <array>
        <string>{sys.executable}</string>
        <string>{self.project_root}/run.py</string>
        <string>all</string>
    </array>
    <key>WorkingDirectory</key>
    <string>{self.project_root}</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>{self.project_root}/logs/service.log</string>
    <key>StandardErrorPath</key>
    <string>{self.project_root}/logs/service_error.log</string>
</dict>
</plist>
"""

            plist_file = self.deployment_dir / "com.itsm.wechatbot.plist"
            plist_file.parent.mkdir(exist_ok=True)

            with open(plist_file, "w") as f:
                f.write(plist_content)

            self.logger.info(f"macOS服务文件已创建: {plist_file}")
            self.logger.info("安装命令: sudo cp deployment/com.itsm.wechatbot.plist /Library/LaunchDaemons/")
            self.logger.info("加载命令: sudo launchctl load /Library/LaunchDaemons/com.itsm.wechatbot.plist")

            return True

        except Exception as e:
            self.logger.error(f"创建macOS服务失败: {e}")
            return False

    def create_docker_config(self) -> bool:
        """创建Docker配置"""
        try:
            self.logger.info("创建Docker配置...")

            # Dockerfile
            dockerfile_content = """FROM python:3.9-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
COPY requirements.txt .
COPY . .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 创建必要的目录
RUN mkdir -p logs data/reports templates

# 暴露端口
EXPOSE 8501

# 启动命令
CMD ["python", "run.py", "all"]
"""

            dockerfile = self.deployment_dir / "Dockerfile"
            with open(dockerfile, "w") as f:
                f.write(dockerfile_content)

            # docker-compose.yml
            compose_content = f"""version: '3.8'

services:
  itsm-bot:
    build:
      context: .
      dockerfile: {self.deployment_dir}/Dockerfile
    container_name: itsm-wechat-bot
    restart: unless-stopped
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./templates:/app/templates
      - ./.env:/app/.env
    environment:
      - TZ=Asia/Shanghai
"""

            compose_file = self.deployment_dir / "docker-compose.yml"
            with open(compose_file, "w") as f:
                f.write(compose_content)

            self.logger.info(f"Docker配置已创建:")
            self.logger.info(f"  - Dockerfile: {dockerfile}")
            self.logger.info(f"  - docker-compose.yml: {compose_file}")
            self.logger.info("构建命令: docker-compose -f deployment/docker-compose.yml build")
            self.logger.info("启动命令: docker-compose -f deployment/docker-compose.yml up -d")

            return True

        except Exception as e:
            self.logger.error(f"创建Docker配置失败: {e}")
            return False

    def generate_deployment_report(self) -> bool:
        """生成部署报告"""
        try:
            report_time = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = self.deployment_dir / f"deployment_report_{report_time}.md"

            report_content = f"""# ITSM微信机器人部署报告

## 部署信息
- 部署时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 项目路径: {self.project_root}
- Python版本: {platform.python_version()}
- 操作系统: {platform.system()} {platform.release()}

## 部署步骤

### 1. 环境准备
```bash
# 克隆项目
git clone <项目地址>
cd ITSM_WeChat_Bot

# 设置环境
python deploy.py --setup
```

### 2. 配置系统
编辑 `.env` 文件，配置以下信息：
- AI API密钥 (OpenAI/Claude)
- ITSM系统API配置
- 微信相关配置

### 3. 安装依赖
```bash
python deploy.py --install
```

### 4. 初始化数据库
```bash
python deploy.py --init-db
```

### 5. 运行测试
```bash
python deploy.py --test
```

### 6. 启动系统

#### 方式一：直接运行
```bash
# 启动Web界面
python run.py web

# 启动微信机器人
python run.py bot

# 同时启动所有
python run.py all
```

#### 方式二：使用服务文件
根据操作系统选择相应的服务文件：
- Linux: `deployment/itsm-wechat-bot.service`
- Windows: `deployment/start_bot.bat`
- macOS: `deployment/com.itsm.wechatbot.plist`

#### 方式三：使用Docker
```bash
cd deployment
docker-compose up -d
```

## 访问地址
- Web管理界面: http://localhost:8501
- 日志文件: `logs/` 目录
- 数据文件: `data/` 目录

## 故障排除
1. 检查 `.env` 文件配置是否正确
2. 查看日志文件: `logs/itsm_bot_*.log`
3. 运行测试: `python test_system.py`
4. 检查端口占用: `netstat -tuln | grep 8501`

## 维护命令
```bash
# 查看服务状态
python run.py status

# 生成月度报告
python -c "from src.ai.report_generator import report_generator; report_generator.generate_monthly_report()"

# 备份数据
cp -r data/ data_backup_$(date +%Y%m%d)
```

---

*部署完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

            with open(report_file, "w", encoding="utf-8") as f:
                f.write(report_content)

            self.logger.info(f"部署报告已生成: {report_file}")
            return True

        except Exception as e:
            self.logger.error(f"生成部署报告失败: {e}")
            return False

    def deploy(self, options: dict) -> bool:
        """执行部署"""
        try:
            self.logger.info("开始部署ITSM微信机器人系统...")

            steps = []

            if options.get("setup"):
                steps.append(("环境设置", self.setup_environment))

            if options.get("install"):
                steps.append(("依赖安装", self.install_dependencies))

            if options.get("init_db"):
                steps.append(("数据库初始化", self.initialize_database))

            if options.get("test"):
                steps.append(("系统测试", self.run_tests))

            if options.get("create_service"):
                steps.append(("创建服务文件", lambda: self.create_service_files()))

            if options.get("create_docker"):
                steps.append(("创建Docker配置", self.create_docker_config))

            # 执行部署步骤
            for step_name, step_func in steps:
                self.logger.info(f"执行步骤: {step_name}")
                if not step_func():
                    self.logger.error(f"步骤失败: {step_name}")
                    return False

            # 生成部署报告
            self.generate_deployment_report()

            self.logger.info("部署完成！")
            self.logger.info("请按照部署报告中的说明配置和启动系统。")

            return True

        except Exception as e:
            self.logger.error(f"部署失败: {e}")
            return False


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="ITSM微信机器人部署工具")
    parser.add_argument("--setup", action="store_true", help="设置环境")
    parser.add_argument("--install", action="store_true", help="安装依赖")
    parser.add_argument("--init-db", action="store_true", help="初始化数据库")
    parser.add_argument("--test", action="store_true", help="运行测试")
    parser.add_argument("--create-service", action="store_true", help="创建服务文件")
    parser.add_argument("--create-docker", action="store_true", help="创建Docker配置")
    parser.add_argument("--all", action="store_true", help="执行完整部署")

    args = parser.parse_args()

    # 如果指定了--all，设置所有选项
    if args.all:
        args.setup = True
        args.install = True
        args.init_db = True
        args.test = True
        args.create_service = True
        args.create_docker = True

    # 如果没有指定任何选项，显示帮助
    if not any(vars(args).values()):
        parser.print_help()
        return

    print("=" * 60)
    print("ITSM微信机器人部署工具")
    print("=" * 60)
    print()

    options = {
        "setup": args.setup,
        "install": args.install,
        "init_db": args.init_db,
        "test": args.test,
        "create_service": args.create_service,
        "create_docker": args.create_docker
    }

    manager = DeploymentManager()
    success = manager.deploy(options)

    if success:
        print()
        print("✅ 部署成功！")
        print("请查看 deployment/ 目录下的部署报告和配置文件。")
    else:
        print()
        print("❌ 部署失败！")
        print("请检查错误信息并重新尝试。")

    print()
    print("=" * 60)


if __name__ == "__main__":
    main()