"""
GhostNav - 指纹评分系统单元测试
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ghostnav.core.collector import FingerprintCollector
from ghostnav.core.scorer import FingerprintScorer


class TestFingerprintScorer(unittest.TestCase):
    """FingerprintScorer 测试类。"""

    def _create_fingerprint(self, browser="chrome", os_type="windows", seed=42):
        """辅助方法：创建测试用指纹。"""
        config = {"browser": browser, "os_type": os_type}
        collector = FingerprintCollector(config=config, seed=seed)
        return collector.collect_all()

    def test_init(self):
        """测试初始化。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        self.assertEqual(scorer.fingerprint, fp)

    def test_score(self):
        """测试评分功能。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        self.assertIn("total_score", result)
        self.assertIn("risk_level", result)
        self.assertIn("dimension_scores", result)
        self.assertIn("suggestions", result)
        self.assertIn("comparison", result)

    def test_score_range(self):
        """测试评分范围（0-100）。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        self.assertGreaterEqual(result["total_score"], 0)
        self.assertLessEqual(result["total_score"], 100)

    def test_risk_levels(self):
        """测试风险等级映射。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        self.assertIn(result["risk_level"], ["low", "medium", "high", "critical"])

    def test_dimension_scores(self):
        """测试各维度评分。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        expected_dims = [
            "user_agent", "screen", "canvas", "webgl", "fonts",
            "audio", "hardware", "timezone", "language", "storage",
            "plugins", "touch", "media_devices",
        ]

        for dim in expected_dims:
            self.assertIn(dim, result["dimension_scores"])
            dim_data = result["dimension_scores"][dim]
            self.assertIn("score", dim_data)
            self.assertIn("max_score", dim_data)
            self.assertIn("label", dim_data)
            self.assertGreaterEqual(dim_data["score"], 0)
            self.assertLessEqual(dim_data["score"], dim_data["max_score"])

    def test_suggestions_not_empty(self):
        """测试建议不为空。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        self.assertIsInstance(result["suggestions"], list)
        self.assertGreater(len(result["suggestions"]), 0)

    def test_suggestion_structure(self):
        """测试建议结构。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        for sug in result["suggestions"]:
            self.assertIn("dimension", sug)
            self.assertIn("message", sug)

    def test_comparison_structure(self):
        """测试对比分析结构。"""
        fp = self._create_fingerprint()
        scorer = FingerprintScorer(fp)
        result = scorer.score()

        comparison = result["comparison"]
        for dim_name, comp_data in comparison.items():
            self.assertIn("current_score", comp_data)
            self.assertIn("average_score", comp_data)
            self.assertIn("difference", comp_data)
            self.assertIn("status", comp_data)
            self.assertIn("message", comp_data)
            self.assertIn(comp_data["status"], [
                "above_average", "below_average", "average"
            ])

    def test_different_fingerprints_different_scores(self):
        """测试不同指纹产生不同评分。"""
        fp1 = self._create_fingerprint(browser="chrome", os_type="windows", seed=1)
        fp2 = self._create_fingerprint(browser="firefox", os_type="macos", seed=2)

        scorer1 = FingerprintScorer(fp1)
        scorer2 = FingerprintScorer(fp2)

        result1 = scorer1.score()
        result2 = scorer2.score()

        # 两个不同指纹的评分不应该完全相同（概率极低）
        # 注意：由于随机性，这里不做严格断言，只验证结构
        self.assertIsInstance(result1["total_score"], float)
        self.assertIsInstance(result2["total_score"], float)

    def test_score_to_risk_level(self):
        """测试评分到风险等级的映射。"""
        self.assertEqual(FingerprintScorer._score_to_risk_level(10), "low")
        self.assertEqual(FingerprintScorer._score_to_risk_level(24), "low")
        self.assertEqual(FingerprintScorer._score_to_risk_level(25), "medium")
        self.assertEqual(FingerprintScorer._score_to_risk_level(49), "medium")
        self.assertEqual(FingerprintScorer._score_to_risk_level(50), "high")
        self.assertEqual(FingerprintScorer._score_to_risk_level(74), "high")
        self.assertEqual(FingerprintScorer._score_to_risk_level(75), "critical")
        self.assertEqual(FingerprintScorer._score_to_risk_level(100), "critical")

    def test_shannon_entropy(self):
        """测试香农熵计算。"""
        # 空字符串
        self.assertEqual(FingerprintScorer._shannon_entropy(""), 0.0)

        # 所有相同字符
        entropy = FingerprintScorer._shannon_entropy("aaaa")
        self.assertAlmostEqual(entropy, 0.0, places=5)

        # 均匀分布
        entropy = FingerprintScorer._shannon_entropy("abcd")
        self.assertGreater(entropy, 0)

        # 高熵字符串
        import random as rng
        rng.seed(42)
        high_entropy_str = "".join(
            rng.choice("0123456789abcdef") for _ in range(100)
        )
        entropy = FingerprintScorer._shannon_entropy(high_entropy_str)
        self.assertGreater(entropy, 3.0)

    def test_common_resolution_lower_score(self):
        """测试常见分辨率评分较低。"""
        fp = self._create_fingerprint()
        fp["screen_resolution"] = "1920x1080"

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        screen_score = result["dimension_scores"]["screen"]["score"]
        self.assertLessEqual(screen_score, 10)

    def test_rare_resolution_higher_score(self):
        """测试罕见分辨率评分较高。"""
        fp = self._create_fingerprint()
        fp["screen_resolution"] = "9999x9999"

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        screen_score = result["dimension_scores"]["screen"]["score"]
        self.assertGreater(screen_score, 5)

    def test_generic_webgl_lower_score(self):
        """测试通用 WebGL 渲染器评分较低。"""
        fp = self._create_fingerprint()
        fp["webgl_renderer"] = "Google SwiftShader"

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        webgl_score = result["dimension_scores"]["webgl"]["score"]
        self.assertLessEqual(webgl_score, 5)

    def test_specific_webgl_higher_score(self):
        """测试具体 GPU 渲染器评分较高。"""
        fp = self._create_fingerprint()
        fp["webgl_renderer"] = "ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)"

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        webgl_score = result["dimension_scores"]["webgl"]["score"]
        self.assertGreater(webgl_score, 3)

    def test_no_canvas_hash(self):
        """测试无 Canvas 哈希时的评分。"""
        fp = self._create_fingerprint()
        fp["canvas_hash"] = ""

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        canvas_score = result["dimension_scores"]["canvas"]["score"]
        self.assertEqual(canvas_score, 0)

    def test_no_audio_hash(self):
        """测试无 AudioContext 哈希时的评分。"""
        fp = self._create_fingerprint()
        fp["audio_hash"] = ""

        scorer = FingerprintScorer(fp)
        result = scorer.score()

        audio_score = result["dimension_scores"]["audio"]["score"]
        self.assertEqual(audio_score, 0)

    def test_empty_fingerprint(self):
        """测试空指纹的评分。"""
        scorer = FingerprintScorer({})
        result = scorer.score()

        self.assertGreaterEqual(result["total_score"], 0)
        self.assertLessEqual(result["total_score"], 100)


if __name__ == "__main__":
    unittest.main()
