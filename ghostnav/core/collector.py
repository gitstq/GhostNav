"""
GhostNav - 指纹采集引擎

模拟采集浏览器环境指纹数据，支持全维度采集和指定维度采集。
不调用真实浏览器，而是基于参数和内置数据库生成逼真的指纹数据。
"""

import hashlib
import random
import time

from ghostnav.utils import fingerprint_db as fdb


# 所有支持的指纹维度
ALL_DIMENSIONS = [
    "user_agent",
    "screen",
    "timezone",
    "language",
    "platform",
    "canvas",
    "webgl",
    "fonts",
    "audio",
    "hardware",
    "touch",
    "media_devices",
    "storage",
    "dnt",
    "plugins",
]


class FingerprintCollector:
    """浏览器指纹采集器。

    模拟采集多维度浏览器指纹数据，支持全量采集和指定维度采集。
    基于内置数据库生成逼真的指纹配置。

    Attributes:
        config: 采集配置字典。
        seed: 随机种子（用于可复现的指纹生成）。
    """

    def __init__(self, config=None, seed=None):
        """初始化指纹采集器。

        Args:
            config: 采集配置，可包含 browser, os_type, language, timezone 等字段。
                    若为 None，则使用随机配置。
            seed: 随机种子，用于可复现的指纹生成。
        """
        self.config = config or {}
        self.seed = seed
        if seed is not None:
            random.seed(seed)

        # 确定浏览器和操作系统
        self.browser = self.config.get("browser")
        self.os_type = self.config.get("os_type")

        # 如果只指定了浏览器，随机选择兼容的操作系统
        if self.browser and not self.os_type:
            compatible_os = fdb.get_os_for_browser(self.browser)
            self.os_type = random.choice(compatible_os)

        # 如果只指定了操作系统，随机选择兼容的浏览器
        if self.os_type and not self.browser:
            compatible_browsers = fdb.get_browser_for_os(self.os_type)
            self.browser = random.choice(compatible_browsers)

        # 如果都未指定，随机选择
        if not self.browser:
            self.browser = random.choice(list(fdb.USER_AGENTS.keys()))
        if not self.os_type:
            compatible_os = fdb.get_os_for_browser(self.browser)
            self.os_type = random.choice(compatible_os)

        # 确定设备类型
        self.device_type = fdb.get_device_type(self.os_type)

        # 确定语言和时区
        self.language = self.config.get("language") or fdb.get_language()
        self.timezone = self.config.get("timezone") or fdb.get_timezone()

    def _get_canvas_hash(self):
        """生成模拟的 Canvas 指纹哈希。

        Returns:
            Canvas 哈希字符串。
        """
        seed_str = f"{self.browser}_{self.os_type}_{self.device_type}_{random.random()}"
        return fdb.simulate_canvas_hash(seed_str)

    def _get_audio_hash(self):
        """生成模拟的 AudioContext 指纹哈希。

        Returns:
            AudioContext 哈希字符串。
        """
        seed_str = f"audio_{self.browser}_{self.os_type}_{random.random()}"
        return fdb.simulate_audio_hash(seed_str)

    def collect_user_agent(self):
        """采集 User-Agent 指纹。

        Returns:
            包含 user_agent 字段的字典。
        """
        ua = fdb.get_user_agent(self.browser, self.os_type)
        return {
            "user_agent": ua,
            "browser_family": self.browser,
            "os_family": self.os_type,
        }

    def collect_screen(self):
        """采集屏幕相关指纹。

        Returns:
            包含屏幕信息的字典。
        """
        width, height = fdb.get_screen_resolution(self.device_type)
        return {
            "screen_resolution": f"{width}x{height}",
            "screen_width": width,
            "screen_height": height,
            "available_screen_resolution": f"{width}x{height - 40}",
            "color_depth": fdb.get_color_depth(),
            "pixel_ratio": fdb.get_pixel_ratio(),
        }

    def collect_timezone(self):
        """采集时区指纹。

        Returns:
            包含时区信息的字典。
        """
        return {
            "timezone": self.timezone,
            "timezone_offset": self._get_timezone_offset(self.timezone),
        }

    def collect_language(self):
        """采集语言指纹。

        Returns:
            包含语言信息的字典。
        """
        return {
            "language": self.language,
            "languages": [self.language, "en-US", "en"],
        }

    def collect_platform(self):
        """采集平台信息。

        Returns:
            包含平台信息的字典。
        """
        return {
            "platform": fdb.get_platform(self.os_type),
            "os_type": self.os_type,
            "device_type": self.device_type,
        }

    def collect_canvas(self):
        """采集 Canvas 指纹。

        Returns:
            包含 Canvas 哈希的字典。
        """
        return {
            "canvas_hash": self._get_canvas_hash(),
        }

    def collect_webgl(self):
        """采集 WebGL 指纹。

        Returns:
            包含 WebGL 渲染信息的字典。
        """
        vendor, renderer = fdb.get_webgl_renderer(self.os_type)
        return {
            "webgl_vendor": vendor,
            "webgl_renderer": renderer,
            "webgl_hash": hashlib.md5(
                (vendor + renderer).encode()
            ).hexdigest()[:24],
        }

    def collect_fonts(self):
        """采集字体列表指纹。

        Returns:
            包含字体列表的字典。
        """
        fonts = fdb.get_fonts(self.os_type)
        return {
            "fonts": fonts,
            "font_count": len(fonts),
        }

    def collect_audio(self):
        """采集 AudioContext 指纹。

        Returns:
            包含音频哈希的字典。
        """
        return {
            "audio_hash": self._get_audio_hash(),
        }

    def collect_hardware(self):
        """采集硬件信息指纹。

        Returns:
            包含硬件配置的字典。
        """
        return {
            "hardware_concurrency": fdb.get_hardware_concurrency(self.device_type),
            "device_memory": fdb.get_device_memory(self.device_type),
        }

    def collect_touch(self):
        """采集触摸支持指纹。

        Returns:
            包含触摸支持信息的字典。
        """
        max_points, supported = fdb.get_touch_support(self.device_type)
        return {
            "max_touch_points": max_points,
            "touch_support": supported,
        }

    def collect_media_devices(self):
        """采集媒体设备指纹。

        Returns:
            包含媒体设备数量的字典。
        """
        devices = fdb.get_media_devices(self.device_type)
        return {
            "media_devices": devices,
            "audioinput_count": devices["audioinput"],
            "audiooutput_count": devices["audiooutput"],
            "videoinput_count": devices["videoinput"],
        }

    def collect_storage(self):
        """采集存储支持指纹。

        Returns:
            包含存储支持信息的字典。
        """
        return {
            "cookie_enabled": fdb.STORAGE_SUPPORT["cookie"],
            "local_storage": fdb.STORAGE_SUPPORT["localStorage"],
            "session_storage": fdb.STORAGE_SUPPORT["sessionStorage"],
            "indexed_db": fdb.STORAGE_SUPPORT["indexedDB"],
            "open_database": True,  # 大多数浏览器支持
        }

    def collect_dnt(self):
        """采集 Do Not Track 设置。

        Returns:
            包含 DNT 设置的字典。
        """
        dnt = fdb.get_dnt()
        return {
            "dnt": dnt,
            "dnt_enabled": dnt == "1",
        }

    def collect_plugins(self):
        """采集浏览器插件指纹。

        Returns:
            包含插件列表的字典。
        """
        plugins = fdb.get_plugins(self.browser)
        return {
            "plugins": plugins,
            "plugin_count": len(plugins),
        }

    def collect_all(self):
        """采集所有维度的指纹数据。

        Returns:
            包含所有指纹维度的完整字典。
        """
        fingerprint = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "collector_version": "1.0.0",
        }

        for dimension in ALL_DIMENSIONS:
            collect_method = getattr(self, f"collect_{dimension}", None)
            if collect_method:
                result = collect_method()
                fingerprint.update(result)

        return fingerprint

    def collect_specific(self, dimensions):
        """采集指定维度的指纹数据。

        Args:
            dimensions: 要采集的维度名称列表。

        Returns:
            包含指定维度的指纹字典。
        """
        fingerprint = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "collector_version": "1.0.0",
        }

        for dimension in dimensions:
            collect_method = getattr(self, f"collect_{dimension}", None)
            if collect_method:
                result = collect_method()
                fingerprint.update(result)

        return fingerprint

    @staticmethod
    def _get_timezone_offset(timezone_str):
        """根据时区名称获取 UTC 偏移量（分钟）。

        Args:
            timezone_str: 时区标识符（如 "Asia/Shanghai"）。

        Returns:
            UTC 偏移分钟数。
        """
        # 常见时区偏移映射
        tz_offsets = {
            "America/New_York": -300,
            "America/Chicago": -360,
            "America/Denver": -420,
            "America/Los_Angeles": -480,
            "America/Sao_Paulo": -180,
            "America/Argentina/Buenos_Aires": -180,
            "America/Mexico_City": -360,
            "America/Toronto": -300,
            "Europe/London": 0,
            "Europe/Paris": 60,
            "Europe/Berlin": 60,
            "Europe/Madrid": 60,
            "Europe/Rome": 60,
            "Europe/Amsterdam": 60,
            "Europe/Moscow": 180,
            "Europe/Istanbul": 180,
            "Asia/Dubai": 240,
            "Asia/Kolkata": 330,
            "Asia/Shanghai": 480,
            "Asia/Hong_Kong": 480,
            "Asia/Tokyo": 540,
            "Asia/Seoul": 540,
            "Asia/Taipei": 480,
            "Asia/Singapore": 480,
            "Asia/Bangkok": 420,
            "Asia/Jakarta": 420,
            "Australia/Sydney": 660,
            "Pacific/Auckland": 720,
            "Africa/Lagos": 60,
            "Africa/Johannesburg": 120,
        }
        return tz_offsets.get(timezone_str, 0)
