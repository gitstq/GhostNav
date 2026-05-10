"""
GhostNav - 指纹评分系统

评估浏览器指纹的唯一性和可识别性，基于熵值计算各维度的信息量，
综合评估浏览器可追踪性，并与"平均浏览器"进行对比分析。
"""

import math
from collections import Counter

from ghostnav.utils import fingerprint_db as fdb


class FingerprintScorer:
    """浏览器指纹评分器。

    评估指纹的唯一性（0-100分），分数越高表示越容易被追踪。
    基于熵值计算各维度的信息贡献，提供降唯一性建议。

    Attributes:
        fingerprint: 待评分的指纹数据。
    """

    def __init__(self, fingerprint):
        """初始化指纹评分器。

        Args:
            fingerprint: 浏览器指纹数据字典。
        """
        self.fingerprint = fingerprint
        self.dimension_scores = {}
        self.total_score = 0

    def score(self):
        """计算指纹唯一性评分。

        Returns:
            包含总分、各维度分数和建议的完整评分报告。
        """
        self.dimension_scores = {}

        # 计算各维度分数
        self._score_user_agent()
        self._score_screen()
        self._score_canvas()
        self._score_webgl()
        self._score_fonts()
        self._score_audio()
        self._score_hardware()
        self._score_timezone()
        self._score_language()
        self._score_storage()
        self._score_plugins()
        self._score_touch()
        self._score_media_devices()

        # 计算总分（加权平均）
        total_score = self._calculate_total_score()
        self.total_score = total_score

        # 生成建议
        suggestions = self._generate_suggestions()

        # 与平均浏览器对比
        comparison = self._compare_with_average()

        return {
            "total_score": round(total_score, 1),
            "risk_level": self._score_to_risk_level(total_score),
            "dimension_scores": self.dimension_scores,
            "suggestions": suggestions,
            "comparison": comparison,
        }

    def _score_user_agent(self):
        """评估 User-Agent 维度的唯一性。"""
        ua = self.fingerprint.get("user_agent", "")

        if not ua:
            score = 0
            entropy = 0
        else:
            # UA 的熵值
            entropy = self._shannon_entropy(ua)
            # UA 包含的信息量较高，但常见 UA 的区分度有限
            # 基于版本号、操作系统等子串的组合来评估
            unique_parts = set(ua.split())
            score = min(entropy * 3, 15)

        self.dimension_scores["user_agent"] = {
            "score": round(score, 1),
            "max_score": 15,
            "entropy": round(entropy, 2),
            "label": "User-Agent",
        }

    def _score_screen(self):
        """评估屏幕配置维度的唯一性。"""
        resolution = self.fingerprint.get("screen_resolution", "")
        color_depth = self.fingerprint.get("color_depth", 24)
        pixel_ratio = self.fingerprint.get("pixel_ratio", 1.0)

        # 常见分辨率得分低，罕见分辨率得分高
        common_resolutions = {"1920x1080", "1366x768", "1536x864", "1440x900",
                              "1280x720", "2560x1440", "390x844", "375x812"}
        if resolution in common_resolutions:
            res_score = 3
        else:
            res_score = 8

        # 色彩深度
        if color_depth == 24:
            cd_score = 1
        else:
            cd_score = 3

        # 像素比
        common_pr = [1.0, 1.25, 1.5, 2.0]
        pr_score = 2 if pixel_ratio in common_pr else 5

        score = res_score + cd_score + pr_score
        max_score = 15

        self.dimension_scores["screen"] = {
            "score": round(score, 1),
            "max_score": max_score,
            "label": "屏幕配置",
        }

    def _score_canvas(self):
        """评估 Canvas 指纹维度的唯一性。"""
        canvas_hash = self.fingerprint.get("canvas_hash", "")

        if not canvas_hash:
            score = 0
        else:
            entropy = self._shannon_entropy(canvas_hash)
            # Canvas 哈希通常具有很高的熵值
            score = min(entropy * 2.5, 15)

        self.dimension_scores["canvas"] = {
            "score": round(score, 1),
            "max_score": 15,
            "entropy": round(self._shannon_entropy(canvas_hash), 2) if canvas_hash else 0,
            "label": "Canvas 指纹",
        }

    def _score_webgl(self):
        """评估 WebGL 指纹维度的唯一性。"""
        renderer = self.fingerprint.get("webgl_renderer", "")

        if not renderer:
            score = 0
        else:
            # 通用渲染器得分低
            generic = ["SwiftShader", "llvmpipe", "Google SwiftShader"]
            if any(g in renderer for g in generic):
                score = 2
            else:
                # 具体 GPU 信息具有很高的唯一性
                entropy = self._shannon_entropy(renderer)
                score = min(entropy * 2, 12)

        self.dimension_scores["webgl"] = {
            "score": round(score, 1),
            "max_score": 12,
            "label": "WebGL 指纹",
        }

    def _score_fonts(self):
        """评估字体列表维度的唯一性。"""
        fonts = self.fingerprint.get("fonts", [])
        font_count = self.fingerprint.get("font_count", len(fonts))

        if font_count == 0:
            score = 0
        elif font_count < 20:
            score = 3
        elif font_count < 50:
            score = 6
        elif font_count < 80:
            score = 9
        else:
            score = 12

        self.dimension_scores["fonts"] = {
            "score": round(score, 1),
            "max_score": 12,
            "font_count": font_count,
            "label": "字体列表",
        }

    def _score_audio(self):
        """评估 AudioContext 指纹维度的唯一性。"""
        audio_hash = self.fingerprint.get("audio_hash", "")

        if not audio_hash:
            score = 0
        else:
            score = 5  # AudioContext 指纹通常具有中等唯一性

        self.dimension_scores["audio"] = {
            "score": round(score, 1),
            "max_score": 8,
            "label": "AudioContext",
        }

    def _score_hardware(self):
        """评估硬件配置维度的唯一性。"""
        concurrency = self.fingerprint.get("hardware_concurrency", 0)
        memory = self.fingerprint.get("device_memory", 0)

        # 常见配置得分低
        common_concurrency = [4, 8, 2, 16]
        common_memory = [8, 4, 16, 2]

        c_score = 2 if concurrency in common_concurrency else 5
        m_score = 2 if memory in common_memory else 4

        score = c_score + m_score

        self.dimension_scores["hardware"] = {
            "score": round(score, 1),
            "max_score": 8,
            "label": "硬件配置",
        }

    def _score_timezone(self):
        """评估时区维度的唯一性。"""
        timezone = self.fingerprint.get("timezone", "")

        # 时区的区分度取决于用户所在地区
        common_tz = ["America/New_York", "Europe/London", "Asia/Shanghai",
                     "America/Los_Angeles", "Europe/Paris", "Asia/Tokyo"]
        if timezone in common_tz:
            score = 2
        else:
            score = 4

        self.dimension_scores["timezone"] = {
            "score": round(score, 1),
            "max_score": 4,
            "label": "时区",
        }

    def _score_language(self):
        """评估语言维度的唯一性。"""
        language = self.fingerprint.get("language", "")

        common_langs = ["en-US", "zh-CN", "en-GB", "es-ES", "hi-IN",
                        "ja-JP", "de-DE", "fr-FR"]
        if language in common_langs:
            score = 1
        else:
            score = 3

        self.dimension_scores["language"] = {
            "score": round(score, 1),
            "max_score": 3,
            "label": "语言",
        }

    def _score_storage(self):
        """评估存储支持维度的唯一性。"""
        # 现代浏览器几乎都支持所有存储类型，区分度很低
        score = 1

        self.dimension_scores["storage"] = {
            "score": round(score, 1),
            "max_score": 3,
            "label": "存储支持",
        }

    def _score_plugins(self):
        """评估插件维度的唯一性。"""
        plugin_count = self.fingerprint.get("plugin_count", 0)

        if plugin_count == 0:
            score = 1  # 无插件反而更常见
        elif plugin_count <= 3:
            score = 2
        else:
            score = 4

        self.dimension_scores["plugins"] = {
            "score": round(score, 1),
            "max_score": 4,
            "label": "浏览器插件",
        }

    def _score_touch(self):
        """评估触摸支持维度的唯一性。"""
        touch_support = self.fingerprint.get("touch_support", False)
        max_touch = self.fingerprint.get("max_touch_points", 0)

        if not touch_support:
            score = 1  # 无触摸支持很常见（桌面端）
        else:
            score = 2

        self.dimension_scores["touch"] = {
            "score": round(score, 1),
            "max_score": 3,
            "label": "触摸支持",
        }

    def _score_media_devices(self):
        """评估媒体设备维度的唯一性。"""
        audioinput = self.fingerprint.get("audioinput_count", 0)
        videoinput = self.fingerprint.get("videoinput_count", 0)

        # 设备数量越多越独特
        total = audioinput + videoinput
        if total <= 2:
            score = 1
        elif total <= 4:
            score = 3
        else:
            score = 5

        self.dimension_scores["media_devices"] = {
            "score": round(score, 1),
            "max_score": 5,
            "label": "媒体设备",
        }

    def _calculate_total_score(self):
        """计算加权总分。

        Returns:
            总分（0-100）。
        """
        total = 0
        total_max = 0

        # 权重映射：高区分度维度权重更高
        weights = {
            "canvas": 1.5,
            "webgl": 1.3,
            "fonts": 1.2,
            "user_agent": 1.1,
            "audio": 1.0,
            "screen": 1.0,
            "hardware": 0.8,
            "timezone": 0.6,
            "language": 0.5,
            "storage": 0.3,
            "plugins": 0.5,
            "touch": 0.4,
            "media_devices": 0.6,
        }

        for dim_name, dim_data in self.dimension_scores.items():
            weight = weights.get(dim_name, 1.0)
            total += dim_data["score"] * weight
            total_max += dim_data["max_score"] * weight

        if total_max == 0:
            return 0

        # 归一化到 0-100
        normalized = (total / total_max) * 100
        return min(normalized, 100)

    @staticmethod
    def _score_to_risk_level(score):
        """将评分转换为风险等级。

        Args:
            score: 唯一性评分（0-100）。

        Returns:
            风险等级字符串。
        """
        if score < 25:
            return "low"
        elif score < 50:
            return "medium"
        elif score < 75:
            return "high"
        else:
            return "critical"

    def _generate_suggestions(self):
        """生成降低指纹唯一性的建议。

        Returns:
            建议列表。
        """
        suggestions = []

        # 按分数从高到低排序
        sorted_dims = sorted(
            self.dimension_scores.items(),
            key=lambda x: x[1]["score"] / x[1]["max_score"] if x[1]["max_score"] > 0 else 0,
            reverse=True,
        )

        for dim_name, dim_data in sorted_dims:
            ratio = dim_data["score"] / dim_data["max_score"] if dim_data["max_score"] > 0 else 0

            if ratio > 0.6:
                suggestion = self._get_dim_suggestion(dim_name, dim_data)
                if suggestion:
                    suggestion["dimension"] = dim_name
                    suggestions.append(suggestion)

        if not suggestions:
            suggestions.append({
                "dimension": "总体",
                "message": "当前指纹唯一性较低，追踪风险较小。保持良好的隐私习惯即可。",
                "priority": "low",
            })

        return suggestions

    def _get_dim_suggestion(self, dim_name, dim_data):
        """获取特定维度的降唯一性建议。

        Args:
            dim_name: 维度名称。
            dim_data: 维度评分数据。

        Returns:
            建议字典，或 None。
        """
        suggestions_map = {
            "canvas": {
                "message": "Canvas 指纹唯一性较高。建议使用 CanvasBlocker 或 "
                           "随机化 Canvas 渲染结果的扩展。",
                "priority": "high",
            },
            "webgl": {
                "message": "WebGL 暴露了具体 GPU 信息。建议禁用 WebGL 或使用 "
                           "通用渲染器（如 SwiftShader）。",
                "priority": "high",
            },
            "fonts": {
                "message": "字体列表较大，增加了指纹唯一性。建议限制字体枚举访问 "
                           "或使用字体随机化工具。",
                "priority": "medium",
            },
            "user_agent": {
                "message": "User-Agent 包含较多识别信息。可考虑使用 User-Agent "
                           "轮换扩展，但注意与其他指纹维度保持一致。",
                "priority": "medium",
            },
            "audio": {
                "message": "AudioContext 指纹可被用于追踪。建议使用 Tor Browser "
                           "或启用音频指纹保护。",
                "priority": "medium",
            },
            "screen": {
                "message": "屏幕配置较为独特。可通过虚拟显示或窗口大小随机化 "
                           "来降低唯一性。",
                "priority": "low",
            },
            "hardware": {
                "message": "硬件配置信息可被用于识别。可通过修改 navigator 属性 "
                           "来模糊硬件信息。",
                "priority": "low",
            },
        }

        return suggestions_map.get(dim_name)

    def _compare_with_average(self):
        """与"平均浏览器"进行对比分析。

        Returns:
            对比结果字典。
        """
        # "平均浏览器"的参考分数
        avg_scores = {
            "user_agent": 8.0,
            "screen": 6.0,
            "canvas": 10.0,
            "webgl": 7.0,
            "fonts": 5.0,
            "audio": 4.0,
            "hardware": 4.0,
            "timezone": 2.0,
            "language": 1.5,
            "storage": 1.0,
            "plugins": 1.5,
            "touch": 1.0,
            "media_devices": 2.0,
        }

        comparison = {}
        for dim_name, dim_data in self.dimension_scores.items():
            avg = avg_scores.get(dim_name, 0)
            current = dim_data["score"]
            diff = current - avg

            if diff > 2:
                status = "above_average"
                message = f"高于平均 {diff:.1f} 分"
            elif diff < -2:
                status = "below_average"
                message = f"低于平均 {abs(diff):.1f} 分"
            else:
                status = "average"
                message = "接近平均水平"

            comparison[dim_name] = {
                "current_score": current,
                "average_score": avg,
                "difference": round(diff, 1),
                "status": status,
                "message": message,
            }

        return comparison

    @staticmethod
    def _shannon_entropy(data):
        """计算数据的香农熵。

        Args:
            data: 输入字符串。

        Returns:
            熵值（bits）。
        """
        if not data:
            return 0.0

        freq = Counter(data)
        length = len(data)
        entropy = 0.0

        for count in freq.values():
            probability = count / length
            if probability > 0:
                entropy -= probability * math.log2(probability)

        return entropy
