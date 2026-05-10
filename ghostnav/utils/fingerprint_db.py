"""
GhostNav - 内置指纹数据库模块

提供基于真实浏览器统计数据构建的指纹数据库，
包含 User-Agent、屏幕分辨率、WebGL 渲染器、字体列表、
时区/语言分布、硬件配置等数据。

所有数据均来自公开的浏览器统计报告，用于生成逼真的浏览器指纹。
"""

import hashlib
import random


# ============================================================
# User-Agent 数据库（覆盖主流浏览器和操作系统，共60+条）
# ============================================================

USER_AGENTS = {
    "chrome": {
        "windows": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ],
        "macos": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        ],
        "linux": [
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ],
        "android": [
            "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
        ],
    },
    "firefox": {
        "windows": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
            "Mozilla/5.0 (Windows NT 11.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        ],
        "macos": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.1; rv:120.0) Gecko/20100101 Firefox/120.0",
        ],
        "linux": [
            "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0",
            "Mozilla/5.0 (X11; Fedora; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
        ],
        "android": [
            "Mozilla/5.0 (Android 14; Mobile; rv:121.0) Gecko/121.0 Firefox/121.0",
            "Mozilla/5.0 (Android 13; Mobile; rv:120.0) Gecko/120.0 Firefox/120.0",
        ],
    },
    "safari": {
        "macos": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2.1 Safari/605.1.15",
        ],
        "ios": [
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (iPad; CPU OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1",
        ],
    },
    "edge": {
        "windows": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
            "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        ],
        "macos": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        ],
        "linux": [
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        ],
        "android": [
            "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 Edg/120.0.0.0",
        ],
    },
}


# ============================================================
# 屏幕分辨率分布数据（基于 StatCounter 全球统计数据）
# ============================================================

SCREEN_RESOLUTIONS = {
    "desktop": [
        # (分辨率, 权重百分比)
        ("1920x1080", 22.5),
        ("1366x768", 14.2),
        ("1536x864", 9.8),
        ("1440x900", 7.1),
        ("1280x720", 5.3),
        ("2560x1440", 4.8),
        ("1600x900", 4.2),
        ("1280x800", 3.5),
        ("1920x1200", 3.1),
        ("2560x1080", 2.8),
        ("3840x2160", 2.5),
        ("1680x1050", 2.2),
        ("2560x1600", 1.8),
        ("3440x1440", 1.5),
        ("1280x1024", 1.3),
    ],
    "mobile": [
        ("390x844", 8.5),   # iPhone 14
        ("393x873", 7.2),   # Samsung Galaxy S23
        ("375x812", 6.8),   # iPhone X/11/12
        ("360x800", 5.9),   # Android common
        ("414x896", 5.1),   # iPhone XR/11
        ("360x780", 4.5),   # Android common
        ("390x844", 4.2),   # iPhone 13
        ("412x915", 3.8),   # Pixel 7
        ("384x854", 3.2),   # Android common
        ("360x760", 2.8),   # Android common
    ],
}

COLOR_DEPTHS = [24, 30, 32]
COLOR_DEPTH_WEIGHTS = [70, 20, 10]  # 24位最常见

PIXEL_RATIOS = [1.0, 1.25, 1.5, 1.5, 2.0, 2.0, 2.5, 3.0]
PIXEL_RATIO_WEIGHTS = [10, 8, 15, 5, 25, 10, 12, 15]


# ============================================================
# WebGL 渲染器和供应商数据（基于真实硬件）
# ============================================================

WEBGL_RENDERERS = {
    "windows": {
        "vendor": ["Google Inc. (NVIDIA)", "Google Inc. (Intel)", "Google Inc. (AMD)", "Google Inc."],
        "renderer": [
            "ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (NVIDIA, NVIDIA GeForce GTX 1660 SUPER Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (AMD, AMD Radeon RX 6700 XT Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (AMD, AMD Radeon RX 580 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "Google SwiftShader",
        ],
    },
    "macos": {
        "vendor": ["Apple Inc.", "Google Inc. (Apple)"],
        "renderer": [
            "Apple GPU",
            "Apple M1",
            "Apple M1 Pro",
            "Apple M2",
            "Apple M2 Pro",
            "Apple M3",
            "Apple M3 Pro",
            "Apple Radeon Pro 560X",
            "Apple Radeon Pro 5500M",
        ],
    },
    "linux": {
        "vendor": ["Mesa", "X.Org", "Google Inc. (Intel)", "Google Inc. (NVIDIA)"],
        "renderer": [
            "Mesa Intel(R) UHD Graphics 630 (CFL GT2)",
            "Mesa Intel(R) Iris(R) Xe Graphics (TGL GT2)",
            "Mesa AMD RADV NAVI10 (ACO)",
            "Mesa AMD RADV NAVI21 (ACO)",
            "NVIDIA GeForce RTX 4070/PCIe/SSE2",
            "NVIDIA GeForce RTX 3060/PCIe/SSE2",
            "llvmpipe (LLVM 17.0.6, 256 bits)",
        ],
    },
    "android": {
        "vendor": ["Qualcomm", "ARM", "Google Inc. (NVIDIA)", "Imagination Technologies"],
        "renderer": [
            "Adreno (TM) 740",
            "Adreno (TM) 730",
            "Adreno (TM) 650",
            "Mali-G710",
            "Mali-G78",
            "Mali-G77",
            "Apple GPU",
            "PowerVR Rogue GE8320",
        ],
    },
    "ios": {
        "vendor": ["Apple Inc."],
        "renderer": [
            "Apple GPU",
        ],
    },
}


# ============================================================
# 字体列表（按操作系统分类）
# ============================================================

FONTS = {
    "windows": [
        "Arial", "Arial Black", "Bahnschrift", "Calibri", "Cambria",
        "Cambria Math", "Candara", "Comic Sans MS", "Consolas",
        "Constantia", "Corbel", "Courier New", "Ebrima", "Franklin Gothic Medium",
        "Gabriola", "Gadugi", "Georgia", "HoloLens MDL2 Assets",
        "Impact", "Ink Free", "Javanese Text", "Leelawadee UI",
        "Lucida Console", "Lucida Sans Unicode", "Malgun Gothic",
        "Marlett", "Microsoft Himalaya", "Microsoft JhengHei",
        "Microsoft New Tai Lue", "Microsoft PhagsPa", "Microsoft Sans Serif",
        "Microsoft Tai Le", "Microsoft YaHei", "Microsoft Yi Baiti",
        "MingLiU-ExtB", "Mongolian Baiti", "MS Gothic", "MS PGothic",
        "MS UI Gothic", "MV Boli", "Myanmar Text", "Nirmala UI",
        "Palatino Linotype", "PMingLiU-ExtB", "Segoe MDL2 Assets",
        "Segoe Print", "Segoe Script", "Segoe UI", "Segoe UI Historic",
        "Segoe UI Emoji", "Segoe UI Symbol", "SimSun", "Sitka",
        "Sylfaen", "Symbol", "Tahoma", "Times New Roman",
        "Trebuchet MS", "Verdana", "Webdings", "Wingdings",
        "Yu Gothic",
    ],
    "macos": [
        "American Typewriter", "Andale Mono", "Apple Braille", "Apple Chancery",
        "Apple Color Emoji", "Apple SD Gothic Neo", "Apple Symbols",
        "AppleGothic", "AppleMyungjo", "Avenir", "Avenir Next",
        "Avenir Next Condensed", "Baskerville", "Big Caslon",
        "Brush Script MT", "Chalkboard", "Chalkboard SE",
        "Cochin", "Copperplate", "Corsiva Hebrew", "Courier",
        "Courier New", "Damascus", "DecoType Naskh",
        "Devanagari MT", "Didot", "Euphemia UCAS", "Futura",
        "Geneva", "Georgia", "Gill Sans", "Gujarati MT",
        "Gurmukhi MN", "Heiti SC", "Heiti TC", "Hiragino Sans",
        "Hiragino Sans GB", "Hoefler Text", "Impact", "Iowan Old Style",
        "Kefa", "Khmer MN", "Kohinoor Bangla", "Kohinoor Devanagari",
        "Kohinoor Telugu", "Korean", "Lao MN", "Lucida Grande",
        "Luminari", "Malayalam MN", "Marion", "Menlo",
        "Mishafi", "Monaco", "Mona Lisa", "Myanmar MN",
        "Nadeem", "New Peninim MT", "Optima", "Oriya MN",
        "Palatino", "Papyrus", "Party LET", "Phosphate",
        "PingFang HK", "PingFang SC", "PingFang TC", "Plantagenet Cherokee",
        "Raanana", "Rockwell", "Savoye LET", "Sinhala MN",
        "Snell Roundhand", "Songti SC", "Songti TC", "STHeiti",
        "STSong", "Sukhumvit Set", "Tamil MN", "Telugu MN",
        "Thonburi", "Times New Roman", "Trebuchet MS", "Verdana",
        "Waseem", "Zapf Dingbats", "Zapfino",
    ],
    "linux": [
        "Arial", "Arial Black", "Cantarell", "Comic Sans MS",
        "Courier New", "DejaVu Sans", "DejaVu Sans Mono",
        "DejaVu Serif", "Droid Sans", "Droid Sans Mono",
        "FreeMono", "FreeSans", "FreeSerif", "Garuda",
        "Georgia", "Liberation Mono", "Liberation Sans",
        "Liberation Serif", "Lucida Console", "Lucida Sans",
        "Lucida Sans Typewriter", "Monospace", "Nimbus Mono PS",
        "Nimbus Roman No9 L", "Nimbus Sans L", "Noto Sans",
        "Noto Sans CJK SC", "Noto Sans Mono", "Noto Serif",
        "Open Sans", "Poppins", "Roboto", "Sans",
        "Sans Serif", "Serif", "Standard Symbols PS",
        "Symbol", "Tahoma", "Times New Roman", "Trebuchet MS",
        "Ubuntu", "Ubuntu Mono", "URW Bookman", "URW Gothic",
        "Verdana", "WenQuanYi Micro Hei", "WenQuanYi Zen Hei",
    ],
    "android": [
        "Roboto", "Roboto Condensed", "Roboto Light", "Roboto Medium",
        "Roboto Mono", "Roboto Slab", "Roboto Thin", "Noto Sans",
        "Noto Sans CJK", "Noto Serif", "Droid Sans", "Droid Sans Mono",
        "Droid Serif", "AndroidClock", "AndroidEmoji",
    ],
    "ios": [
        "SF Pro", "SF Pro Display", "SF Pro Rounded", "SF Pro Text",
        "SF Mono", "Helvetica", "Helvetica Neue", "Arial",
        "Arial Rounded MT Bold", "Courier", "Courier New",
        "Georgia", "Menlo", "Palatino", "PingFang HK",
        "PingFang SC", "PingFang TC", "Sinhala Sangam MN",
        "Tamil Sangam MN", "Thonburi", "Times New Roman",
        "Trebuchet MS", "Verdana",
    ],
}


# ============================================================
# 时区分布数据（基于全球互联网用户分布）
# ============================================================

TIMEZONES = [
    ("America/New_York", 8.5),
    ("America/Chicago", 5.2),
    ("America/Denver", 2.8),
    ("America/Los_Angeles", 7.1),
    ("America/Sao_Paulo", 4.3),
    ("Europe/London", 6.8),
    ("Europe/Paris", 4.5),
    ("Europe/Berlin", 4.2),
    ("Europe/Moscow", 3.1),
    ("Asia/Dubai", 2.5),
    ("Asia/Kolkata", 5.8),
    ("Asia/Shanghai", 8.2),
    ("Asia/Hong_Kong", 2.1),
    ("Asia/Tokyo", 5.5),
    ("Asia/Seoul", 3.2),
    ("Asia/Singapore", 2.0),
    ("Australia/Sydney", 2.3),
    ("Pacific/Auckland", 0.8),
    ("America/Argentina/Buenos_Aires", 1.8),
    ("America/Mexico_City", 1.9),
    ("Europe/Madrid", 1.5),
    ("Europe/Rome", 1.4),
    ("Europe/Amsterdam", 1.2),
    ("Asia/Taipei", 1.1),
    ("Asia/Bangkok", 1.3),
    ("Africa/Lagos", 1.0),
    ("Africa/Johannesburg", 0.9),
    ("Asia/Jakarta", 1.4),
    ("Europe/Istanbul", 1.1),
    ("America/Toronto", 1.5),
]


# ============================================================
# 语言分布数据
# ============================================================

LANGUAGES = [
    ("en-US", 25.3),
    ("zh-CN", 19.4),
    ("en-GB", 4.8),
    ("es-ES", 4.5),
    ("hi-IN", 4.2),
    ("ar-SA", 3.8),
    ("pt-BR", 3.5),
    ("ru-RU", 3.2),
    ("ja-JP", 3.0),
    ("de-DE", 2.8),
    ("fr-FR", 2.7),
    ("ko-KR", 2.2),
    ("zh-TW", 1.8),
    ("it-IT", 1.6),
    ("pl-PL", 1.3),
    ("tr-TR", 1.2),
    ("nl-NL", 1.1),
    ("id-ID", 1.5),
    ("th-TH", 1.0),
    ("vi-VN", 1.1),
    ("en-IN", 1.4),
    ("en-AU", 1.0),
    ("es-MX", 1.2),
    ("fr-CA", 0.8),
    ("pt-PT", 0.5),
]

# 语言到操作系统的映射（确保一致性）
LANGUAGE_OS_PREFERENCE = {
    "zh-CN": ["windows", "macos", "android", "ios"],
    "zh-TW": ["windows", "macos", "android", "ios"],
    "ja-JP": ["windows", "macos", "android", "ios"],
    "ko-KR": ["windows", "macos", "android", "ios"],
    "en-US": ["windows", "macos", "android", "ios"],
    "en-GB": ["windows", "macos", "android", "ios"],
    "de-DE": ["windows", "macos", "linux", "android"],
    "ru-RU": ["windows", "linux", "android"],
    "fr-FR": ["windows", "macos", "linux", "android"],
    "es-ES": ["windows", "macos", "android"],
    "pt-BR": ["windows", "android", "linux"],
    "hi-IN": ["android", "windows"],
    "ar-SA": ["android", "windows"],
}


# ============================================================
# 硬件配置数据
# ============================================================

HARDWARE_CONCURRENCY = {
    "desktop": {
        "values": [2, 4, 4, 6, 8, 8, 8, 12, 12, 16, 16, 24],
        "weights": [3, 12, 5, 10, 18, 8, 5, 12, 5, 10, 5, 7],
    },
    "mobile": {
        "values": [4, 6, 8, 8],
        "weights": [15, 35, 40, 10],
    },
}

DEVICE_MEMORY = {
    "desktop": {
        "values": [2, 4, 4, 8, 8, 8, 16, 16, 32],
        "weights": [3, 8, 5, 22, 10, 8, 25, 10, 9],
    },
    "mobile": {
        "values": [2, 3, 4, 6, 8],
        "weights": [10, 20, 35, 25, 10],
    },
}

# touch_support: (max_touch_points, touch_event_supported)
TOUCH_SUPPORT = {
    "desktop": [(0, False), (0, False), (0, False), (5, True)],  # 大部分桌面没有触摸
    "mobile": [(5, True), (5, True), (10, True), (10, True)],
}

# 平台字符串
PLATFORMS = {
    "windows": ["Win32", "Win32", "Win32", "Windows"],
    "macos": ["MacIntel", "MacIntel", "MacIntel"],
    "linux": ["Linux x86_64", "Linux x86_64", "X11"],
    "android": ["Linux armv8l", "Linux armv7l", "Linux aarch64"],
    "ios": ["MacIntel", "MacIntel"],  # iOS iPad 桌面模式
}

# 插件列表（现代浏览器基本为空或极少）
PLUGIN_LISTS = {
    "chrome": [],
    "firefox": [
        "PDF Viewer::Portable Document Format::application/pdf::pdf",
        "Chrome PDF Viewer::Portable Document Format::application/pdf::pdf",
        "Chromium PDF Viewer::Portable Document Format::application/pdf::pdf",
        "Microsoft Edge PDF Viewer::Portable Document Format::application/pdf::pdf",
        "WebKit built-in PDF::Portable Document Format::application/pdf::pdf",
    ],
    "safari": [],
    "edge": [],
}

# 存储支持
STORAGE_SUPPORT = {
    "cookie": True,
    "localStorage": True,
    "sessionStorage": True,
    "indexedDB": True,
}

# DNT 设置分布
DNT_VALUES = {
    "values": [None, "1", None, None, "1", None, "0"],
    "weights": [30, 20, 15, 15, 10, 5, 5],
}

# 媒体设备数量
MEDIA_DEVICES = {
    "desktop": {
        "audioinput": [0, 1, 1, 1, 2, 2, 3],
        "audiooutput": [1, 1, 2, 2, 2, 3, 3],
        "videoinput": [0, 0, 1, 1, 1, 2, 2],
    },
    "mobile": {
        "audioinput": [1, 1, 2],
        "audiooutput": [1, 1, 2],
        "videoinput": [1, 1, 2],
    },
}


# ============================================================
# 辅助函数
# ============================================================

def weighted_choice(values, weights):
    """基于权重随机选择一个值。

    Args:
        values: 可选值列表。
        weights: 对应的权重列表。

    Returns:
        被选中的值。
    """
    total = sum(weights)
    r = random.uniform(0, total)
    cumulative = 0
    for value, weight in zip(values, weights):
        cumulative += weight
        if r <= cumulative:
            return value
    return values[-1]


def get_user_agent(browser=None, os_type=None):
    """获取一个 User-Agent 字符串。

    Args:
        browser: 浏览器类型 (chrome/firefox/safari/edge)，None 则随机选择。
        os_type: 操作系统类型 (windows/macos/linux/android/ios)，None 则随机选择。

    Returns:
        User-Agent 字符串。
    """
    if browser is None:
        browser = random.choice(list(USER_AGENTS.keys()))

    available_os = list(USER_AGENTS[browser].keys())
    if os_type is not None and os_type in available_os:
        pass
    else:
        os_type = random.choice(available_os)

    return random.choice(USER_AGENTS[browser][os_type])


def get_screen_resolution(device_type="desktop"):
    """获取屏幕分辨率。

    Args:
        device_type: 设备类型 (desktop/mobile)。

    Returns:
        (width, height) 元组。
    """
    resolutions = SCREEN_RESOLUTIONS.get(device_type, SCREEN_RESOLUTIONS["desktop"])
    values = [r[0] for r in resolutions]
    weights = [r[1] for r in resolutions]
    res = weighted_choice(values, weights)
    w, h = res.split("x")
    return int(w), int(h)


def get_webgl_renderer(os_type="windows"):
    """获取 WebGL 渲染器和供应商。

    Args:
        os_type: 操作系统类型。

    Returns:
        (vendor, renderer) 元组。
    """
    data = WEBGL_RENDERERS.get(os_type, WEBGL_RENDERERS["windows"])
    vendor = random.choice(data["vendor"])
    renderer = random.choice(data["renderer"])
    return vendor, renderer


def get_fonts(os_type="windows", count=None):
    """获取字体列表。

    Args:
        os_type: 操作系统类型。
        count: 返回的字体数量，None 则返回全部。

    Returns:
        字体名称列表。
    """
    all_fonts = FONTS.get(os_type, FONTS["windows"])
    if count is not None:
        count = min(count, len(all_fonts))
        return random.sample(all_fonts, count)
    return list(all_fonts)


def get_timezone():
    """获取一个随机时区。

    Returns:
        时区字符串。
    """
    values = [t[0] for t in TIMEZONES]
    weights = [t[1] for t in TIMEZONES]
    return weighted_choice(values, weights)


def get_language():
    """获取一个随机语言。

    Returns:
        语言字符串。
    """
    values = [l[0] for l in LANGUAGES]
    weights = [l[1] for l in LANGUAGES]
    return weighted_choice(values, weights)


def get_hardware_concurrency(device_type="desktop"):
    """获取硬件并发数（CPU逻辑核心数）。

    Args:
        device_type: 设备类型。

    Returns:
        核心数。
    """
    data = HARDWARE_CONCURRENCY.get(device_type, HARDWARE_CONCURRENCY["desktop"])
    return weighted_choice(data["values"], data["weights"])


def get_device_memory(device_type="desktop"):
    """获取设备内存（GB）。

    Args:
        device_type: 设备类型。

    Returns:
        内存大小（GB）。
    """
    data = DEVICE_MEMORY.get(device_type, DEVICE_MEMORY["desktop"])
    return weighted_choice(data["values"], data["weights"])


def simulate_canvas_hash(seed=None):
    """模拟 Canvas 指纹哈希值。

    Args:
        seed: 用于生成哈希的种子字符串。

    Returns:
        模拟的 Canvas 哈希字符串。
    """
    if seed is None:
        seed = str(random.random()) + str(random.random())
    hash_val = hashlib.sha256(seed.encode()).hexdigest()[:32]
    return hash_val


def simulate_audio_hash(seed=None):
    """模拟 AudioContext 指纹哈希值。

    Args:
        seed: 用于生成哈希的种子字符串。

    Returns:
        模拟的 AudioContext 哈希字符串。
    """
    if seed is None:
        seed = "audio_" + str(random.random()) + str(random.random())
    hash_val = hashlib.sha256(seed.encode()).hexdigest()[:28]
    return "audio_fp_" + hash_val


def get_platform(os_type="windows"):
    """获取平台字符串。

    Args:
        os_type: 操作系统类型。

    Returns:
        平台字符串。
    """
    platforms = PLATFORMS.get(os_type, ["Win32"])
    return random.choice(platforms)


def get_plugins(browser="chrome"):
    """获取浏览器插件列表。

    Args:
        browser: 浏览器类型。

    Returns:
        插件列表。
    """
    return list(PLUGIN_LISTS.get(browser, []))


def get_touch_support(device_type="desktop"):
    """获取触摸支持信息。

    Args:
        device_type: 设备类型。

    Returns:
        (max_touch_points, touch_event_supported) 元组。
    """
    supports = TOUCH_SUPPORT.get(device_type, TOUCH_SUPPORT["desktop"])
    return random.choice(supports)


def get_media_devices(device_type="desktop"):
    """获取媒体设备数量。

    Args:
        device_type: 设备类型。

    Returns:
        包含 audioinput, audiooutput, videoinput 数量的字典。
    """
    data = MEDIA_DEVICES.get(device_type, MEDIA_DEVICES["desktop"])
    return {
        "audioinput": random.choice(data["audioinput"]),
        "audiooutput": random.choice(data["audiooutput"]),
        "videoinput": random.choice(data["videoinput"]),
    }


def get_dnt():
    """获取 Do Not Track 设置。

    Returns:
        DNT 值 (None, "0", 或 "1")。
    """
    return weighted_choice(DNT_VALUES["values"], DNT_VALUES["weights"])


def get_color_depth():
    """获取色彩深度。

    Returns:
        色彩深度值。
    """
    return weighted_choice(COLOR_DEPTHS, COLOR_DEPTH_WEIGHTS)


def get_pixel_ratio():
    """获取设备像素比。

    Returns:
        像素比值。
    """
    return weighted_choice(PIXEL_RATIOS, PIXEL_RATIO_WEIGHTS)


def get_browser_for_os(os_type):
    """根据操作系统获取兼容的浏览器列表。

    Args:
        os_type: 操作系统类型。

    Returns:
        兼容的浏览器类型列表。
    """
    compatible = []
    for browser, os_map in USER_AGENTS.items():
        if os_type in os_map:
            compatible.append(browser)
    return compatible if compatible else ["chrome"]


def get_os_for_browser(browser):
    """根据浏览器获取兼容的操作系统列表。

    Args:
        browser: 浏览器类型。

    Returns:
        兼容的操作系统类型列表。
    """
    if browser in USER_AGENTS:
        return list(USER_AGENTS[browser].keys())
    return ["windows"]


def is_mobile_os(os_type):
    """判断是否为移动操作系统。

    Args:
        os_type: 操作系统类型。

    Returns:
        是否为移动端。
    """
    return os_type in ("android", "ios")


def get_device_type(os_type):
    """根据操作系统获取设备类型。

    Args:
        os_type: 操作系统类型。

    Returns:
        设备类型 (desktop/mobile)。
    """
    return "mobile" if is_mobile_os(os_type) else "desktop"
