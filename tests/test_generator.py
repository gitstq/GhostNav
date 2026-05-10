"""
GhostNav - 指纹生成器单元测试
"""

import unittest
import sys
import os
import json
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ghostnav.core.generator import FingerprintGenerator


class TestFingerprintGenerator(unittest.TestCase):
    """FingerprintGenerator 测试类。"""

    def test_init_default(self):
        """测试默认初始化。"""
        gen = FingerprintGenerator()
        self.assertIsNone(gen.browser)
        self.assertIsNone(gen.os_type)

    def test_init_with_browser(self):
        """测试指定浏览器初始化。"""
        gen = FingerprintGenerator(browser="chrome")
        self.assertEqual(gen.browser, "chrome")

    def test_init_with_os(self):
        """测试指定操作系统初始化。"""
        gen = FingerprintGenerator(os_type="windows")
        self.assertEqual(gen.os_type, "windows")

    def test_init_with_both(self):
        """测试同时指定浏览器和操作系统。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows")
        self.assertEqual(gen.browser, "chrome")
        self.assertEqual(gen.os_type, "windows")

    def test_init_invalid_browser(self):
        """测试无效浏览器类型。"""
        with self.assertRaises(ValueError):
            FingerprintGenerator(browser="opera")

    def test_init_invalid_os(self):
        """测试无效操作系统类型。"""
        with self.assertRaises(ValueError):
            FingerprintGenerator(os_type="freebsd")

    def test_init_incompatible(self):
        """测试不兼容的浏览器和操作系统组合。"""
        # Safari 不支持 Linux
        with self.assertRaises(ValueError):
            FingerprintGenerator(browser="safari", os_type="linux")

    def test_generate(self):
        """测试生成单个指纹。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows")
        fp = gen.generate()

        self.assertIsInstance(fp, dict)
        self.assertIn("user_agent", fp)
        self.assertIn("browser_family", fp)
        self.assertIn("os_type", fp)
        self.assertIn("canvas_hash", fp)
        self.assertIn("webgl_vendor", fp)
        self.assertIn("fonts", fp)
        self.assertEqual(fp["browser_family"], "chrome")
        self.assertEqual(fp["os_type"], "windows")
        self.assertIn("Chrome", fp["user_agent"])

    def test_generate_with_seed(self):
        """测试带种子的指纹生成（可复现性）。"""
        gen1 = FingerprintGenerator(browser="chrome", os_type="windows", seed=123)
        gen2 = FingerprintGenerator(browser="chrome", os_type="windows", seed=123)

        fp1 = gen1.generate()
        fp2 = gen2.generate()

        self.assertEqual(fp1["user_agent"], fp2["user_agent"])
        self.assertEqual(fp1["canvas_hash"], fp2["canvas_hash"])
        self.assertEqual(fp1["screen_resolution"], fp2["screen_resolution"])

    def test_generate_different_seeds(self):
        """测试不同种子生成不同指纹。"""
        gen1 = FingerprintGenerator(browser="chrome", os_type="windows", seed=1)
        gen2 = FingerprintGenerator(browser="chrome", os_type="windows", seed=2)

        fp1 = gen1.generate()
        fp2 = gen2.generate()

        # 不同种子应该生成不同的 Canvas 哈希
        self.assertNotEqual(fp1["canvas_hash"], fp2["canvas_hash"])

    def test_generate_without_params(self):
        """测试不指定参数生成指纹。"""
        gen = FingerprintGenerator()
        fp = gen.generate()

        self.assertIsInstance(fp, dict)
        self.assertIn("user_agent", fp)
        self.assertIn("browser_family", fp)
        self.assertIn("os_type", fp)

    def test_generate_batch(self):
        """测试批量生成指纹。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows")
        fps = gen.generate_batch(5)

        self.assertEqual(len(fps), 5)
        for fp in fps:
            self.assertIsInstance(fp, dict)
            self.assertIn("user_agent", fp)
            self.assertIn("batch_index", fp)

    def test_generate_batch_with_seed(self):
        """测试带种子的批量生成。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows", seed=42)
        fps = gen.generate_batch(3)

        # 验证每个指纹都有不同的 batch_index
        indices = [fp["batch_index"] for fp in fps]
        self.assertEqual(indices, [0, 1, 2])

    def test_generate_batch_invalid_count(self):
        """测试无效的批量数量。"""
        gen = FingerprintGenerator()
        with self.assertRaises(ValueError):
            gen.generate_batch(0)
        with self.assertRaises(ValueError):
            gen.generate_batch(-1)

    def test_save_and_load(self):
        """测试指纹保存和加载。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows", seed=42)
        fp = gen.generate()

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            filepath = f.name

        try:
            gen.save(fp, filepath)

            loaded_fp = gen.load(filepath)
            self.assertEqual(fp["user_agent"], loaded_fp["user_agent"])
            self.assertEqual(fp["canvas_hash"], loaded_fp["canvas_hash"])
            self.assertEqual(fp["browser_family"], loaded_fp["browser_family"])
        finally:
            os.unlink(filepath)

    def test_save_creates_directory(self):
        """测试保存时自动创建目录。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows", seed=42)
        fp = gen.generate()

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "subdir", "nested", "fingerprint.json")
            gen.save(fp, filepath)

            self.assertTrue(os.path.exists(filepath))
            loaded = gen.load(filepath)
            self.assertEqual(fp["user_agent"], loaded["user_agent"])

    def test_load_nonexistent_file(self):
        """测试加载不存在的文件。"""
        gen = FingerprintGenerator()
        with self.assertRaises(IOError):
            gen.load("/nonexistent/path/fingerprint.json")

    def test_load_invalid_json(self):
        """测试加载无效的 JSON 文件。"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            f.write("not valid json")
            filepath = f.name

        try:
            gen = FingerprintGenerator()
            with self.assertRaises(json.JSONDecodeError):
                gen.load(filepath)
        finally:
            os.unlink(filepath)

    def test_list_browsers(self):
        """测试列出支持的浏览器。"""
        browsers = FingerprintGenerator.list_browsers()
        self.assertIn("chrome", browsers)
        self.assertIn("firefox", browsers)
        self.assertIn("safari", browsers)
        self.assertIn("edge", browsers)

    def test_list_os_types(self):
        """测试列出支持的操作系统。"""
        os_types = FingerprintGenerator.list_os_types()
        self.assertIn("windows", os_types)
        self.assertIn("macos", os_types)
        self.assertIn("linux", os_types)
        self.assertIn("android", os_types)
        self.assertIn("ios", os_types)

    def test_get_compatible_os(self):
        """测试获取兼容的操作系统。"""
        compatible = FingerprintGenerator.get_compatible_os("chrome")
        self.assertIn("windows", compatible)
        self.assertIn("macos", compatible)
        self.assertIn("linux", compatible)
        self.assertIn("android", compatible)

    def test_get_compatible_browsers(self):
        """测试获取兼容的浏览器。"""
        compatible = FingerprintGenerator.get_compatible_browsers("windows")
        self.assertIn("chrome", compatible)
        self.assertIn("firefox", compatible)
        self.assertIn("edge", compatible)

    def test_generate_firefox_macos(self):
        """测试生成 Firefox + macOS 指纹。"""
        gen = FingerprintGenerator(browser="firefox", os_type="macos")
        fp = gen.generate()

        self.assertEqual(fp["browser_family"], "firefox")
        self.assertEqual(fp["os_type"], "macos")
        self.assertIn("Firefox", fp["user_agent"])

    def test_generate_edge_android(self):
        """测试生成 Edge + Android 指纹。"""
        gen = FingerprintGenerator(browser="edge", os_type="android")
        fp = gen.generate()

        self.assertEqual(fp["browser_family"], "edge")
        self.assertEqual(fp["os_type"], "android")
        self.assertEqual(fp["device_type"], "mobile")

    def test_generate_has_metadata(self):
        """测试生成的指纹包含元数据。"""
        gen = FingerprintGenerator(browser="chrome", os_type="windows")
        fp = gen.generate()

        self.assertIn("generator_version", fp)
        self.assertIn("generated_at", fp)
        self.assertEqual(fp["generator_version"], "1.0.0")

    def test_case_insensitive_browser(self):
        """测试浏览器类型大小写不敏感。"""
        gen = FingerprintGenerator(browser="Chrome")
        self.assertEqual(gen.browser, "chrome")

    def test_case_insensitive_os(self):
        """测试操作系统类型大小写不敏感。"""
        gen = FingerprintGenerator(os_type="Windows")
        self.assertEqual(gen.os_type, "windows")


if __name__ == "__main__":
    unittest.main()
