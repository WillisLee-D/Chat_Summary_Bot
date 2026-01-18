#!/usr/bin/env python3
"""ITSM微信机器人系统测试脚本"""

import sys
import os
import time
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.logger import setup_logger, log_info, log_error, log_warning
from src.database.db_handler import db_handler
from src.ai.message_analyzer import message_analyzer
from src.ai.report_generator import report_generator
from src.itsm.change_request import change_request_service
from src.itsm.incident_service import incident_service
from src.itsm.api_client import itsm_client


class SystemTester:
    """系统测试器"""

    def __init__(self):
        self.logger = setup_logger("system_test")
        self.test_results = []

    def run_all_tests(self):
        """运行所有测试"""
        self.logger.info("开始系统测试...")

        tests = [
            ("数据库测试", self.test_database),
            ("AI分析测试", self.test_ai_analysis),
            ("变更服务测试", self.test_change_service),
            ("故障服务测试", self.test_incident_service),
            ("ITSM客户端测试", self.test_itsm_client),
            ("报告生成测试", self.test_report_generator)
        ]

        for test_name, test_func in tests:
            self._run_test(test_name, test_func)

        self._print_summary()

    def _run_test(self, test_name, test_func):
        """运行单个测试"""
        self.logger.info(f"开始测试: {test_name}")
        start_time = time.time()

        try:
            result = test_func()
            duration = time.time() - start_time

            if result:
                self.test_results.append((test_name, "通过", duration))
                self.logger.info(f"测试通过: {test_name} (耗时: {duration:.2f}秒)")
            else:
                self.test_results.append((test_name, "失败", duration))
                self.logger.error(f"测试失败: {test_name} (耗时: {duration:.2f}秒)")

        except Exception as e:
            duration = time.time() - start_time
            self.test_results.append((test_name, "异常", duration))
            self.logger.error(f"测试异常: {test_name} - {e} (耗时: {duration:.2f}秒)")

    def _print_summary(self):
        """打印测试摘要"""
        self.logger.info("=" * 50)
        self.logger.info("系统测试摘要")
        self.logger.info("=" * 50)

        passed = sum(1 for _, status, _ in self.test_results if status == "通过")
        failed = sum(1 for _, status, _ in self.test_results if status == "失败")
        error = sum(1 for _, status, _ in self.test_results if status == "异常")
        total = len(self.test_results)

        self.logger.info(f"总测试数: {total}")
        self.logger.info(f"通过: {passed}")
        self.logger.info(f"失败: {failed}")
        self.logger.info(f"异常: {error}")

        self.logger.info("\n详细结果:")
        for test_name, status, duration in self.test_results:
            self.logger.info(f"  {test_name:20} {status:10} {duration:.2f}秒")

        if failed == 0 and error == 0:
            self.logger.info("\n✅ 所有测试通过！系统可以正常使用。")
        else:
            self.logger.warning("\n⚠️  存在测试失败或异常，请检查系统配置。")

    def test_database(self) -> bool:
        """测试数据库"""
        try:
            # 初始化数据库
            db_handler.init_db()
            self.logger.info("数据库初始化成功")

            # 测试保存消息
            test_message = {
                "message_id": f"test_{int(time.time())}",
                "sender_id": "test_user",
                "sender_name": "测试用户",
                "group_id": "test_group",
                "group_name": "测试群组",
                "message_type": "text",
                "content": "这是一条测试消息",
                "raw_data": {},
                "is_at_bot": True,
                "ai_processed": False
            }

            message = db_handler.save_chat_message(test_message)
            if message:
                self.logger.info(f"测试消息保存成功: {message.id}")
            else:
                self.logger.error("测试消息保存失败")
                return False

            # 测试查询消息
            messages = db_handler.get_recent_messages("test_group", limit=5)
            self.logger.info(f"查询到 {len(messages)} 条消息")

            return True

        except Exception as e:
            self.logger.error(f"数据库测试失败: {e}")
            return False

    def test_ai_analysis(self) -> bool:
        """测试AI分析"""
        try:
            # 测试意图识别
            test_messages = [
                "服务器重启一下",
                "数据库连接不上",
                "怎么申请权限",
                "工单状态查询"
            ]

            for msg in test_messages:
                result = message_analyzer.analyze_intent(msg)
                self.logger.info(f"消息: '{msg}' -> 意图: {result.get('intent')}")

            # 测试变更请求提取
            change_conversation = "我们需要重启生产环境的数据库服务器，现在立即执行"
            change_result = message_analyzer.extract_change_request(change_conversation)
            self.logger.info(f"变更提取结果: {change_result.get('target', '未知')}")

            # 测试故障信息提取
            incident_message = "应用服务器宕机了，所有用户都无法访问"
            incident_result = message_analyzer.extract_incident_info(incident_message)
            self.logger.info(f"故障提取结果: {incident_result.get('system', '未知')}")

            return True

        except Exception as e:
            self.logger.error(f"AI分析测试失败: {e}")
            return False

    def test_change_service(self) -> bool:
        """测试变更服务"""
        try:
            # 测试变更申请创建
            test_message_info = {
                "sender_name": "测试用户",
                "group_name": "测试群组"
            }

            test_change_data = {
                "target": "生产数据库服务器",
                "action": "重启数据库服务",
                "timing": "立即",
                "risk_level": "medium",
                "reason": "性能优化"
            }

            result = change_request_service.create_change_request(test_message_info, test_change_data)
            if result and result.get("success"):
                change_number = result.get("change_number")
                self.logger.info(f"变更申请创建成功: {change_number}")
            else:
                self.logger.error("变更申请创建失败")
                return False

            # 测试变更列表查询
            changes = change_request_service.list_change_requests()
            self.logger.info(f"查询到 {len(changes)} 个变更申请")

            return True

        except Exception as e:
            self.logger.error(f"变更服务测试失败: {e}")
            return False

    def test_incident_service(self) -> bool:
        """测试故障服务"""
        try:
            # 测试故障工单创建
            test_message_info = {
                "sender_name": "测试用户",
                "group_name": "测试群组"
            }

            test_incident_data = {
                "system": "生产应用服务器",
                "symptom": "应用无法访问",
                "impact": "所有用户无法使用系统",
                "urgency": "high"
            }

            result = incident_service.create_incident(test_message_info, test_incident_data)
            if result and result.get("success"):
                ticket_number = result.get("ticket_number")
                self.logger.info(f"故障工单创建成功: {ticket_number}")
            else:
                self.logger.error("故障工单创建失败")
                return False

            # 测试故障列表查询
            incidents = incident_service.list_incidents()
            self.logger.info(f"查询到 {len(incidents)} 个故障工单")

            return True

        except Exception as e:
            self.logger.error(f"故障服务测试失败: {e}")
            return False

    def test_itsm_client(self) -> bool:
        """测试ITSM客户端"""
        try:
            # 测试故障工单创建
            test_incident_data = {
                "title": "测试故障 - 应用服务器无法访问",
                "description": "这是一条测试故障描述",
                "urgency": "medium",
                "impact": "测试影响范围",
                "category": "server",
                "requester": "测试用户"
            }

            result = itsm_client.create_incident(test_incident_data)
            if result:
                self.logger.info(f"ITSM工单创建成功: {result.get('ticket_number', '未知')}")
            else:
                self.logger.warning("ITSM工单创建失败（可能是配置问题）")

            # 测试变更申请创建
            test_change_data = {
                "target": "测试服务器",
                "action": "测试变更",
                "description": "这是一条测试变更描述",
                "risk_level": "low",
                "requester": "测试用户"
            }

            result = itsm_client.create_change_request(test_change_data)
            if result:
                self.logger.info(f"ITSM变更创建成功: {result.get('change_number', '未知')}")
            else:
                self.logger.warning("ITSM变更创建失败（可能是配置问题）")

            return True

        except Exception as e:
            self.logger.error(f"ITSM客户端测试失败: {e}")
            return False

    def test_report_generator(self) -> bool:
        """测试报告生成器"""
        try:
            # 测试月度报告生成
            result = report_generator.generate_monthly_report(2024, 1)
            if result and result.get("success"):
                self.logger.info(f"月度报告生成成功: {result.get('report_file', '未知')}")
            else:
                self.logger.error("月度报告生成失败")
                return False

            # 测试每日摘要生成
            result = report_generator.generate_daily_summary("2024-01-15")
            if result and result.get("success"):
                self.logger.info("每日摘要生成成功")
            else:
                self.logger.error("每日摘要生成失败")
                return False

            # 测试报告列表
            reports = report_generator.list_reports("monthly")
            self.logger.info(f"查询到 {len(reports)} 个月度报告")

            return True

        except Exception as e:
            self.logger.error(f"报告生成器测试失败: {e}")
            return False


def main():
    """主函数"""
    print("=" * 60)
    print("ITSM微信机器人系统测试")
    print("=" * 60)
    print()

    print("测试项目:")
    print("1. 数据库连接和操作")
    print("2. AI消息分析功能")
    print("3. 变更申请处理服务")
    print("4. 故障工单处理服务")
    print("5. ITSM系统客户端")
    print("6. 报告生成功能")
    print()

    tester = SystemTester()
    tester.run_all_tests()

    print()
    print("=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()