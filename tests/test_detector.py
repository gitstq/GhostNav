"""
GhostNav - 隐私检测器单元测试
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ghostnav.core.collector import FingerprintCollector
from ghostnav.core.detector import PrivacyDetector, RISK_LEVELS


class TestPrivacyDetector(unittest.TestCase):
    """PrivacyDetector 测试类。"""

    def _create_fingerprint(self, browser="chrome", os_type="windows", seed=None):
        """辅助方法：创建测试用指纹。"""
        config = {"browser": browser, "os_type": os_type}
        collector = FingerprintCollector(config=config, seed=seed)
        return collector.collect_all()

    def test_init(self):
        """测试初始化。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        self.assertEqual(detector.fingerprint, fp)

    def test_detect_all(self):
        """测试全量检测。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_all()

        self.assertIn("results", result)
        self.assertIn("overall_risk", result)
        self.assertIn("total_checks", result)
        self.assertGreater(result["total_checks"], 0)
        self.assertGreater(len(result["results"]), 0)
        self.assertIn(result["overall_risk"], ["low", "medium", "high", "critical"])

    def test_detect_specific(self):
        """测试指定检测项。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["webrtc", "canvas"])

        self.assertEqual(result["total_checks"], 2)
        check_names = [r["check_name"] for r in result["results"]]
        self.assertIn("WebRTC IP 泄露检测", check_names)
        self.assertIn("Canvas 指纹唯一性检测", check_names)

    def test_detect_specific_single(self):
        """测试单项检测。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["dnt"])

        self.assertEqual(result["total_checks"], 1)

    def test_detect_specific_empty(self):
        """测试空检测列表。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific([])

        self.assertEqual(result["total_checks"], 0)
        self.assertEqual(result["overall_risk"], "low")

    def test_detect_specific_invalid(self):
        """测试无效的检测项名称。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["nonexistent_check"])

        self.assertEqual(result["total_checks"], 0)

    def test_webrtc_detection_firefox(self):
        """测试 Firefox 的 WebRTC 检测（应有更低风险）。"""
        fp = self._create_fingerprint(browser="firefox", os_type="windows")
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["webrtc"])

        webrtc_result = result["results"][0]
        self.assertEqual(webrtc_result["risk_level"], "low")

    def test_webrtc_detection_chrome(self):
        """测试 Chrome 的 WebRTC 检测（应有更高风险）。"""
        fp = self._create_fingerprint(browser="chrome", os_type="windows")
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["webrtc"])

        webrtc_result = result["results"][0]
        self.assertEqual(webrtc_result["risk_level"], "high")

    def test_canvas_detection(self):
        """测试 Canvas 指纹检测。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["canvas"])

        canvas_result = result["results"][0]
        self.assertIn("risk_level", canvas_result)
        self.assertIn("description", canvas_result)
        self.assertIn("suggestion", canvas_result)
        self.assertIn("details", canvas_result)

    def test_webgl_detection_generic(self):
        """测试通用 WebGL 渲染器检测。"""
        fp = self._create_fingerprint()
        fp["webgl_renderer"] = "Google SwiftShader"
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["webgl"])

        webgl_result = result["results"][0]
        self.assertEqual(webgl_result["risk_level"], "low")

    def test_webgl_detection_specific(self):
        """测试具体 GPU 的 WebGL 检测。"""
        fp = self._create_fingerprint()
        fp["webgl_renderer"] = "ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)"
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["webgl"])

        webgl_result = result["results"][0]
        self.assertEqual(webgl_result["risk_level"], "high")

    def test_audio_detection(self):
        """测试 AudioContext 检测。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["audio"])

        audio_result = result["results"][0]
        self.assertIn(audio_result["risk_level"], ["low", "medium"])

    def test_font_detection_few(self):
        """测试少量字体的检测。"""
        fp = self._create_fingerprint()
        fp["fonts"] = ["Arial", "Times New Roman"]
        fp["font_count"] = 2
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["fonts"])

        font_result = result["results"][0]
        self.assertEqual(font_result["risk_level"], "low")

    def test_font_detection_many(self):
        """测试大量字体的检测。"""
        fp = self._create_fingerprint()
        fp["font_count"] = 80
        fp["fonts"] = [f"Font{i}" for i in range(80)]
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["fonts"])

        font_result = result["results"][0]
        self.assertEqual(font_result["risk_level"], "high")

    def test_plugin_detection_none(self):
        """测试无插件的检测。"""
        fp = self._create_fingerprint()
        fp["plugins"] = []
        fp["plugin_count"] = 0
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["plugins"])

        plugin_result = result["results"][0]
        self.assertEqual(plugin_result["risk_level"], "low")

    def test_language_timezone_match(self):
        """测试语言和时区匹配。"""
        fp = self._create_fingerprint()
        fp["language"] = "en-US"
        fp["timezone"] = "America/New_York"
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["language_timezone"])

        lt_result = result["results"][0]
        self.assertEqual(lt_result["risk_level"], "low")

    def test_language_timezone_mismatch(self):
        """测试语言和时区不匹配。"""
        fp = self._create_fingerprint()
        fp["language"] = "en-US"
        fp["timezone"] = "Asia/Tokyo"
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["language_timezone"])

        lt_result = result["results"][0]
        self.assertEqual(lt_result["risk_level"], "medium")

    def test_dnt_enabled(self):
        """测试 DNT 启用的检测。"""
        fp = self._create_fingerprint()
        fp["dnt"] = "1"
        fp["dnt_enabled"] = True
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["dnt"])

        dnt_result = result["results"][0]
        self.assertEqual(dnt_result["risk_level"], "low")

    def test_dnt_disabled(self):
        """测试 DNT 禁用的检测。"""
        fp = self._create_fingerprint()
        fp["dnt"] = "0"
        fp["dnt_enabled"] = False
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["dnt"])

        dnt_result = result["results"][0]
        self.assertEqual(dnt_result["risk_level"], "medium")

    def test_dnt_not_set(self):
        """测试 DNT 未设置的检测。"""
        fp = self._create_fingerprint()
        fp["dnt"] = None
        fp["dnt_enabled"] = False
        detector = PrivacyDetector(fp)
        result = detector.detect_specific(["dnt"])

        dnt_result = result["results"][0]
        self.assertEqual(dnt_result["risk_level"], "medium")

    def test_overall_risk_levels(self):
        """测试总体风险等级。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_all()

        self.assertIn(result["overall_risk"], ["low", "medium", "high", "critical"])

    def test_result_structure(self):
        """测试检测结果结构。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_all()

        for r in result["results"]:
            self.assertIn("check_name", r)
            self.assertIn("risk_level", r)
            self.assertIn("description", r)
            self.assertIn("suggestion", r)
            self.assertIn("details", r)
            self.assertIn(r["risk_level"], ["low", "medium", "high", "critical"])

    def test_risk_counts(self):
        """测试风险计数。"""
        fp = self._create_fingerprint()
        detector = PrivacyDetector(fp)
        result = detector.detect_all()

        total = (result["high_risk_count"] + result["medium_risk_count"]
                 + result["low_risk_count"])
        self.assertEqual(total, result["total_checks"])

    def test_calculate_hash_entropy(self):
        """测试哈希熵值计算。"""
        # 高熵
        entropy = PrivacyDetector._calculate_hash_entropy("a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4")
        self.assertGreater(entropy, 0)

        # 低熵
        entropy = PrivacyDetector._calculate_hash_entropy("aaaaaaaaaaaaaaaa")
        self.assertLess(entropy, 1)

        # 空字符串
        entropy = PrivacyDetector._calculate_hash_entropy("")
        self.assertEqual(entropy, 0)

    def test_risk_levels_dict(self):
        """测试风险等级定义。"""
        self.assertIn("low", RISK_LEVELS)
        self.assertIn("medium", RISK_LEVELS)
        self.assertIn("high", RISK_LEVELS)
        self.assertIn("critical", RISK_LEVELS)

        self.assertEqual(RISK_LEVELS["low"]["score"], 1)
        self.assertEqual(RISK_LEVELS["critical"]["score"], 4)


if __name__ == "__main__":
    unittest.main()
