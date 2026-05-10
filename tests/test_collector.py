"""
GhostNav - 指纹采集引擎单元测试
"""

import unittest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ghostnav.core.collector import FingerprintCollector, ALL_DIMENSIONS


class TestFingerprintCollector(unittest.TestCase):
    """FingerprintCollector 测试类。"""

    def setUp(self):
        """测试前准备。"""
        self.collector = FingerprintCollector()

    def test_init_default(self):
        """测试默认初始化。"""
        collector = FingerprintCollector()
        self.assertIsNotNone(collector.browser)
        self.assertIsNotNone(collector.os_type)
        self.assertIsNotNone(collector.device_type)
        self.assertIsNotNone(collector.language)
        self.assertIsNotNone(collector.timezone)

    def test_init_with_config(self):
        """测试带配置的初始化。"""
        config = {"browser": "chrome", "os_type": "windows"}
        collector = FingerprintCollector(config=config)
        self.assertEqual(collector.browser, "chrome")
        self.assertEqual(collector.os_type, "windows")
        self.assertEqual(collector.device_type, "desktop")

    def test_init_with_mobile_os(self):
        """测试移动端操作系统初始化。"""
        config = {"os_type": "android"}
        collector = FingerprintCollector(config=config)
        self.assertEqual(collector.device_type, "mobile")
        self.assertIn(collector.browser, ["chrome", "firefox", "edge"])

    def test_init_with_seed(self):
        """测试带种子的初始化（可复现性）。"""
        c1 = FingerprintCollector(seed=42)
        c2 = FingerprintCollector(seed=42)
        self.assertEqual(c1.browser, c2.browser)
        self.assertEqual(c1.os_type, c2.os_type)

    def test_collect_user_agent(self):
        """测试 User-Agent 采集。"""
        result = self.collector.collect_user_agent()
        self.assertIn("user_agent", result)
        self.assertIn("browser_family", result)
        self.assertIn("os_family", result)
        self.assertIsInstance(result["user_agent"], str)
        self.assertTrue(len(result["user_agent"]) > 20)

    def test_collect_screen(self):
        """测试屏幕信息采集。"""
        result = self.collector.collect_screen()
        self.assertIn("screen_resolution", result)
        self.assertIn("screen_width", result)
        self.assertIn("screen_height", result)
        self.assertIn("color_depth", result)
        self.assertIn("pixel_ratio", result)
        self.assertIsInstance(result["screen_width"], int)
        self.assertIsInstance(result["screen_height"], int)
        self.assertGreater(result["screen_width"], 0)
        self.assertGreater(result["screen_height"], 0)

    def test_collect_timezone(self):
        """测试时区采集。"""
        result = self.collector.collect_timezone()
        self.assertIn("timezone", result)
        self.assertIn("timezone_offset", result)
        self.assertIsInstance(result["timezone"], str)
        self.assertIsInstance(result["timezone_offset"], int)

    def test_collect_language(self):
        """测试语言采集。"""
        result = self.collector.collect_language()
        self.assertIn("language", result)
        self.assertIn("languages", result)
        self.assertIsInstance(result["languages"], list)
        self.assertGreater(len(result["languages"]), 0)

    def test_collect_platform(self):
        """测试平台信息采集。"""
        result = self.collector.collect_platform()
        self.assertIn("platform", result)
        self.assertIn("os_type", result)
        self.assertIn("device_type", result)
        self.assertIn(result["device_type"], ["desktop", "mobile"])

    def test_collect_canvas(self):
        """测试 Canvas 指纹采集。"""
        result = self.collector.collect_canvas()
        self.assertIn("canvas_hash", result)
        self.assertIsInstance(result["canvas_hash"], str)
        self.assertEqual(len(result["canvas_hash"]), 32)

    def test_collect_webgl(self):
        """测试 WebGL 指纹采集。"""
        result = self.collector.collect_webgl()
        self.assertIn("webgl_vendor", result)
        self.assertIn("webgl_renderer", result)
        self.assertIn("webgl_hash", result)
        self.assertIsInstance(result["webgl_vendor"], str)
        self.assertIsInstance(result["webgl_renderer"], str)

    def test_collect_fonts(self):
        """测试字体列表采集。"""
        result = self.collector.collect_fonts()
        self.assertIn("fonts", result)
        self.assertIn("font_count", result)
        self.assertIsInstance(result["fonts"], list)
        self.assertGreater(result["font_count"], 0)
        self.assertEqual(len(result["fonts"]), result["font_count"])

    def test_collect_audio(self):
        """测试 AudioContext 指纹采集。"""
        result = self.collector.collect_audio()
        self.assertIn("audio_hash", result)
        self.assertIsInstance(result["audio_hash"], str)
        self.assertTrue(result["audio_hash"].startswith("audio_fp_"))

    def test_collect_hardware(self):
        """测试硬件信息采集。"""
        result = self.collector.collect_hardware()
        self.assertIn("hardware_concurrency", result)
        self.assertIn("device_memory", result)
        self.assertIsInstance(result["hardware_concurrency"], int)
        self.assertIsInstance(result["device_memory"], int)
        self.assertGreater(result["hardware_concurrency"], 0)
        self.assertGreater(result["device_memory"], 0)

    def test_collect_touch(self):
        """测试触摸支持采集。"""
        result = self.collector.collect_touch()
        self.assertIn("max_touch_points", result)
        self.assertIn("touch_support", result)
        self.assertIsInstance(result["max_touch_points"], int)
        self.assertIsInstance(result["touch_support"], bool)

    def test_collect_media_devices(self):
        """测试媒体设备采集。"""
        result = self.collector.collect_media_devices()
        self.assertIn("media_devices", result)
        self.assertIn("audioinput_count", result)
        self.assertIn("audiooutput_count", result)
        self.assertIn("videoinput_count", result)

    def test_collect_storage(self):
        """测试存储支持采集。"""
        result = self.collector.collect_storage()
        self.assertIn("cookie_enabled", result)
        self.assertIn("local_storage", result)
        self.assertIn("session_storage", result)
        self.assertIn("indexed_db", result)
        self.assertTrue(result["cookie_enabled"])
        self.assertTrue(result["local_storage"])

    def test_collect_dnt(self):
        """测试 DNT 设置采集。"""
        result = self.collector.collect_dnt()
        self.assertIn("dnt", result)
        self.assertIn("dnt_enabled", result)
        self.assertIn(result["dnt"], [None, "0", "1"])

    def test_collect_plugins(self):
        """测试插件列表采集。"""
        result = self.collector.collect_plugins()
        self.assertIn("plugins", result)
        self.assertIn("plugin_count", result)
        self.assertIsInstance(result["plugins"], list)

    def test_collect_all(self):
        """测试全维度采集。"""
        fingerprint = self.collector.collect_all()
        self.assertIn("timestamp", fingerprint)
        self.assertIn("collector_version", fingerprint)
        self.assertIn("user_agent", fingerprint)
        self.assertIn("screen_resolution", fingerprint)
        self.assertIn("timezone", fingerprint)
        self.assertIn("language", fingerprint)
        self.assertIn("canvas_hash", fingerprint)
        self.assertIn("webgl_vendor", fingerprint)
        self.assertIn("fonts", fingerprint)
        self.assertIn("audio_hash", fingerprint)

    def test_collect_specific(self):
        """测试指定维度采集。"""
        dimensions = ["user_agent", "screen", "canvas"]
        fingerprint = self.collector.collect_specific(dimensions)
        self.assertIn("user_agent", fingerprint)
        self.assertIn("screen_resolution", fingerprint)
        self.assertIn("canvas_hash", fingerprint)
        # 未指定的维度不应出现
        self.assertNotIn("webgl_vendor", fingerprint)

    def test_collect_specific_empty(self):
        """测试空维度列表采集。"""
        fingerprint = self.collector.collect_specific([])
        self.assertIn("timestamp", fingerprint)
        self.assertNotIn("user_agent", fingerprint)

    def test_all_dimensions_have_collect_methods(self):
        """测试所有维度都有对应的采集方法。"""
        for dim in ALL_DIMENSIONS:
            method_name = f"collect_{dim}"
            self.assertTrue(
                hasattr(self.collector, method_name),
                f"Missing method: {method_name}"
            )

    def test_chrome_windows_config(self):
        """测试 Chrome + Windows 配置。"""
        config = {"browser": "chrome", "os_type": "windows"}
        collector = FingerprintCollector(config=config)
        fp = collector.collect_all()
        self.assertEqual(fp["browser_family"], "chrome")
        self.assertEqual(fp["os_type"], "windows")
        self.assertIn("Chrome", fp["user_agent"])
        self.assertIn("Windows", fp["user_agent"])

    def test_firefox_linux_config(self):
        """测试 Firefox + Linux 配置。"""
        config = {"browser": "firefox", "os_type": "linux"}
        collector = FingerprintCollector(config=config)
        fp = collector.collect_all()
        self.assertEqual(fp["browser_family"], "firefox")
        self.assertEqual(fp["os_type"], "linux")
        self.assertIn("Firefox", fp["user_agent"])

    def test_safari_macos_config(self):
        """测试 Safari + macOS 配置。"""
        config = {"browser": "safari", "os_type": "macos"}
        collector = FingerprintCollector(config=config)
        fp = collector.collect_all()
        self.assertEqual(fp["browser_family"], "safari")
        self.assertEqual(fp["os_type"], "macos")

    def test_timezone_offset(self):
        """测试时区偏移量计算。"""
        offset = FingerprintCollector._get_timezone_offset("Asia/Shanghai")
        self.assertEqual(offset, 480)

        offset = FingerprintCollector._get_timezone_offset("America/New_York")
        self.assertEqual(offset, -300)

        offset = FingerprintCollector._get_timezone_offset("Europe/London")
        self.assertEqual(offset, 0)


if __name__ == "__main__":
    unittest.main()
