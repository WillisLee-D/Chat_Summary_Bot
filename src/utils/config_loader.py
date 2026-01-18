"""配置加载工具"""

import os
import json
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

from src.utils.logger import log_error, log_info


class ConfigLoader:
    """配置加载器"""

    def __init__(self, config_dir: str = "."):
        self.config_dir = Path(config_dir)
        self.configs = {}

    def load_config(self, config_name: str, config_type: str = "env") -> Optional[Dict[str, Any]]:
        """加载配置"""
        try:
            if config_type == "env":
                return self._load_env_config(config_name)
            elif config_type == "json":
                return self._load_json_config(config_name)
            elif config_type == "yaml":
                return self._load_yaml_config(config_name)
            else:
                log_error(f"不支持的配置类型: {config_type}")
                return None

        except Exception as e:
            log_error(f"加载配置失败: {config_name}", exception=e)
            return None

    def _load_env_config(self, config_name: str) -> Dict[str, Any]:
        """加载环境变量配置"""
        config = {}

        # 加载.env文件
        env_file = self.config_dir / f"{config_name}.env"
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        if "=" in line:
                            key, value = line.split("=", 1)
                            config[key.strip()] = value.strip()

        # 合并系统环境变量
        for key, value in os.environ.items():
            if key.startswith(config_name.upper() + "_") or key in config:
                config[key] = value

        log_info(f"环境变量配置加载完成: {config_name}")
        return config

    def _load_json_config(self, config_name: str) -> Dict[str, Any]:
        """加载JSON配置"""
        config_file = self.config_dir / f"{config_name}.json"
        if not config_file.exists():
            log_error(f"配置文件不存在: {config_file}")
            return {}

        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)

        log_info(f"JSON配置加载完成: {config_name}")
        return config

    def _load_yaml_config(self, config_name: str) -> Dict[str, Any]:
        """加载YAML配置"""
        config_file = self.config_dir / f"{config_name}.yaml"
        if not config_file.exists():
            config_file = self.config_dir / f"{config_name}.yml"
            if not config_file.exists():
                log_error(f"配置文件不存在: {config_name}")
                return {}

        with open(config_file, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        log_info(f"YAML配置加载完成: {config_name}")
        return config

    def save_config(self, config_name: str, config: Dict[str, Any], config_type: str = "json") -> bool:
        """保存配置"""
        try:
            if config_type == "json":
                return self._save_json_config(config_name, config)
            elif config_type == "yaml":
                return self._save_yaml_config(config_name, config)
            elif config_type == "env":
                return self._save_env_config(config_name, config)
            else:
                log_error(f"不支持的配置类型: {config_type}")
                return False

        except Exception as e:
            log_error(f"保存配置失败: {config_name}", exception=e)
            return False

    def _save_json_config(self, config_name: str, config: Dict[str, Any]) -> bool:
        """保存JSON配置"""
        config_file = self.config_dir / f"{config_name}.json"

        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

        log_info(f"JSON配置保存完成: {config_name}")
        return True

    def _save_yaml_config(self, config_name: str, config: Dict[str, Any]) -> bool:
        """保存YAML配置"""
        config_file = self.config_dir / f"{config_name}.yaml"

        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config, f, allow_unicode=True, default_flow_style=False)

        log_info(f"YAML配置保存完成: {config_name}")
        return True

    def _save_env_config(self, config_name: str, config: Dict[str, Any]) -> bool:
        """保存环境变量配置"""
        config_file = self.config_dir / f"{config_name}.env"

        with open(config_file, "w", encoding="utf-8") as f:
            for key, value in config.items():
                if value is not None:
                    f.write(f"{key}={value}\n")

        log_info(f"环境变量配置保存完成: {config_name}")
        return True

    def get_config_value(self, config_name: str, key: str, default: Any = None) -> Any:
        """获取配置值"""
        if config_name not in self.configs:
            self.configs[config_name] = self.load_config(config_name)

        config = self.configs.get(config_name, {})
        return config.get(key, default)

    def set_config_value(self, config_name: str, key: str, value: Any) -> bool:
        """设置配置值"""
        if config_name not in self.configs:
            self.configs[config_name] = self.load_config(config_name) or {}

        self.configs[config_name][key] = value
        return True

    def reload_config(self, config_name: str) -> bool:
        """重新加载配置"""
        try:
            self.configs.pop(config_name, None)
            self.load_config(config_name)
            return True
        except Exception as e:
            log_error(f"重新加载配置失败: {config_name}", exception=e)
            return False


# 配置验证函数
def validate_config(config: Dict[str, Any], required_keys: list) -> tuple[bool, list]:
    """验证配置"""
    missing_keys = []
    for key in required_keys:
        if key not in config or config[key] is None:
            missing_keys.append(key)

    if missing_keys:
        log_error(f"配置验证失败，缺少必要字段: {missing_keys}")
        return False, missing_keys

    return True, []


def validate_api_config(config: Dict[str, Any]) -> tuple[bool, str]:
    """验证API配置"""
    required_keys = ["api_url", "api_key"]
    valid, missing = validate_config(config, required_keys)

    if not valid:
        return False, f"缺少必要配置: {missing}"

    # 验证URL格式
    api_url = config.get("api_url", "")
    if not api_url.startswith(("http://", "https://")):
        return False, "API地址格式不正确"

    # 验证API密钥长度
    api_key = config.get("api_key", "")
    if len(api_key) < 10:
        return False, "API密钥长度不足"

    return True, "配置验证通过"


def validate_database_config(config: Dict[str, Any]) -> tuple[bool, str]:
    """验证数据库配置"""
    required_keys = ["database_url"]
    valid, missing = validate_config(config, required_keys)

    if not valid:
        return False, f"缺少必要配置: {missing}"

    # 验证数据库URL格式
    db_url = config.get("database_url", "")
    if not any(db_url.startswith(prefix) for prefix in ["sqlite:///", "postgresql://", "mysql://"]):
        return False, "数据库URL格式不正确"

    return True, "数据库配置验证通过"


# 创建全局配置加载器实例
config_loader = ConfigLoader()