"""
GhostNav - 指纹生成器

基于真实浏览器统计数据生成逼真的随机指纹配置，
支持按浏览器类型和操作系统生成，保证指纹一致性。
"""

import json
import os
import random
import time

from ghostnav.core.collector import FingerprintCollector
from ghostnav.utils import fingerprint_db as fdb


class FingerprintGenerator:
    """浏览器指纹生成器。

    基于内置数据库生成逼真的浏览器指纹，支持：
    - 按浏览器类型生成（Chrome/Firefox/Safari/Edge）
    - 按操作系统生成（Windows/macOS/Linux/Android/iOS）
    - 指纹一致性保证
    - 指纹持久化（保存/加载）

    Attributes:
        browser: 目标浏览器类型。
        os_type: 目标操作系统类型。
    """

    # 支持的浏览器类型
    BROWSERS = ["chrome", "firefox", "safari", "edge"]

    # 支持的操作系统类型
    OS_TYPES = ["windows", "macos", "linux", "android", "ios"]

    def __init__(self, browser=None, os_type=None, seed=None):
        """初始化指纹生成器。

        Args:
            browser: 目标浏览器类型，None 则随机选择。
            os_type: 目标操作系统类型，None 则随机选择。
            seed: 随机种子，用于可复现的指纹生成。
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)

        # 验证并设置浏览器类型
        if browser is not None and browser.lower() not in self.BROWSERS:
            raise ValueError(
                f"不支持的浏览器类型: {browser}。"
                f"支持的类型: {', '.join(self.BROWSERS)}"
            )
        self.browser = browser.lower() if browser else None

        # 验证并设置操作系统类型
        if os_type is not None and os_type.lower() not in self.OS_TYPES:
            raise ValueError(
                f"不支持的操作系统类型: {os_type}。"
                f"支持的类型: {', '.join(self.OS_TYPES)}"
            )
        self.os_type = os_type.lower() if os_type else None

        # 验证浏览器和操作系统的兼容性
        self._validate_compatibility()

    def _validate_compatibility(self):
        """验证浏览器和操作系统的兼容性。

        Raises:
            ValueError: 如果浏览器和操作系统不兼容。
        """
        if self.browser and self.os_type:
            compatible_os = fdb.get_os_for_browser(self.browser)
            if self.os_type not in compatible_os:
                raise ValueError(
                    f"浏览器 {self.browser} 不支持操作系统 {self.os_type}。"
                    f"兼容的操作系统: {', '.join(compatible_os)}"
                )

    def _resolve_browser_and_os(self):
        """确定最终使用的浏览器和操作系统。

        如果某个参数未指定，则根据兼容性随机选择。

        Returns:
            (browser, os_type) 元组。
        """
        browser = self.browser
        os_type = self.os_type

        if browser and not os_type:
            compatible = fdb.get_os_for_browser(browser)
            os_type = random.choice(compatible)
        elif os_type and not browser:
            compatible = fdb.get_browser_for_os(os_type)
            browser = random.choice(compatible)
        elif not browser and not os_type:
            browser = random.choice(self.BROWSERS)
            compatible = fdb.get_os_for_browser(browser)
            os_type = random.choice(compatible)

        return browser, os_type

    def generate(self, config=None):
        """生成一个完整的浏览器指纹。

        Args:
            config: 额外的采集配置，将覆盖默认设置。

        Returns:
            包含完整指纹数据的字典。
        """
        browser, os_type = self._resolve_browser_and_os()

        # 合并配置
        base_config = {
            "browser": browser,
            "os_type": os_type,
        }
        if config:
            base_config.update(config)

        # 使用采集器生成指纹
        collector = FingerprintCollector(
            config=base_config,
            seed=self.seed,
        )
        fingerprint = collector.collect_all()

        # 添加生成器元信息
        fingerprint["generator_version"] = "1.0.0"
        fingerprint["generated_at"] = time.strftime(
            "%Y-%m-%dT%H:%M:%SZ", time.gmtime()
        )

        return fingerprint

    def generate_batch(self, count, config=None):
        """批量生成浏览器指纹。

        Args:
            count: 要生成的指纹数量。
            config: 额外的采集配置。

        Returns:
            包含多个指纹的列表。

        Raises:
            ValueError: 如果 count 小于 1。
        """
        if count < 1:
            raise ValueError("生成数量必须大于 0")

        fingerprints = []
        for i in range(count):
            # 每次使用不同的种子以确保指纹不同
            if self.seed is not None:
                seed = self.seed + i
            else:
                seed = None

            browser, os_type = self._resolve_browser_and_os()

            base_config = {
                "browser": browser,
                "os_type": os_type,
            }
            if config:
                base_config.update(config)

            collector = FingerprintCollector(
                config=base_config,
                seed=seed,
            )
            fingerprint = collector.collect_all()
            fingerprint["generator_version"] = "1.0.0"
            fingerprint["generated_at"] = time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime()
            )
            fingerprint["batch_index"] = i
            fingerprints.append(fingerprint)

        return fingerprints

    def save(self, fingerprint, filepath):
        """保存指纹配置到文件。

        Args:
            fingerprint: 指纹数据字典。
            filepath: 保存路径。

        Raises:
            IOError: 如果保存失败。
        """
        try:
            # 确保目录存在
            dir_path = os.path.dirname(filepath)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(fingerprint, f, indent=2, ensure_ascii=False, default=str)
        except (IOError, OSError) as e:
            raise IOError(f"保存指纹配置失败: {e}")

    def load(self, filepath):
        """从文件加载指纹配置。

        Args:
            filepath: 指纹文件路径。

        Returns:
            指纹数据字典。

        Raises:
            IOError: 如果加载失败。
            json.JSONDecodeError: 如果文件格式无效。
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                fingerprint = json.load(f)
            return fingerprint
        except (IOError, OSError) as e:
            raise IOError(f"加载指纹配置失败: {e}")
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"指纹文件格式无效: {e.msg}", e.doc, e.pos
            )

    @staticmethod
    def list_browsers():
        """列出所有支持的浏览器类型。

        Returns:
            浏览器类型列表。
        """
        return list(FingerprintGenerator.BROWSERS)

    @staticmethod
    def list_os_types():
        """列出所有支持的操作系统类型。

        Returns:
            操作系统类型列表。
        """
        return list(FingerprintGenerator.OS_TYPES)

    @staticmethod
    def get_compatible_os(browser):
        """获取指定浏览器兼容的操作系统列表。

        Args:
            browser: 浏览器类型。

        Returns:
            兼容的操作系统列表。
        """
        return fdb.get_os_for_browser(browser)

    @staticmethod
    def get_compatible_browsers(os_type):
        """获取指定操作系统兼容的浏览器列表。

        Args:
            os_type: 操作系统类型。

        Returns:
            兼容的浏览器列表。
        """
        return fdb.get_browser_for_os(os_type)
