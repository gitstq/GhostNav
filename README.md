<div align="center">

# 👻 GhostNav

**轻量级浏览器指纹伪装与隐私导航 CLI 引擎**
**Lightweight Browser Fingerprint Disguise & Privacy Navigation CLI Engine**
**輕量級瀏覽器指紋偽裝與隱私導航 CLI 引擎**

[![Version](https://img.shields.io/badge/version-v1.0.0-blue.svg)](https://github.com/gitstq/GhostNav)
[![Python](https://img.shields.io/badge/Python-3.8+-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)
[![Dependencies](https://img.shields.io/badge/dependencies-zero-red.svg)]()

[🌐 简体中文](#简体中文) | [🌐 English](#english) | [🌐 繁體中文](#繁體中文)

</div>

---

## 简体中文

### 🎉 项目介绍

GhostNav 是一款**零外部依赖**的轻量级浏览器指纹伪装与隐私导航 CLI 引擎。它集指纹采集、指纹生成、隐私检测、唯一性评分与多格式报告于一体，帮助开发者与隐私爱好者全面掌控浏览器指纹世界。

> 💡 **为什么叫 GhostNav？** Ghost（幽灵）代表"无形无踪"，Nav（Navigation）代表"导航"。我们希望你在网络世界中如幽灵般穿行，不留痕迹。

#### 🆚 与同类项目的差异

| 特性 | GhostNav | CloakBrowser | FingerprintJS |
|------|----------|-------------|---------------|
| 外部依赖 | ❌ 零依赖 | ✅ Playwright | ✅ NPM 包 |
| 运行方式 | CLI 工具 | 浏览器自动化 | JS SDK |
| 内置指纹库 | 60+ 真实指纹 | 有限 | 有限 |
| 指纹一致性 | ✅ 严格保证 | ⚠️ 部分保证 | N/A |
| 输出格式 | 4 种 | 1-2 种 | JSON |
| 隐私检测 | 8 项 | 有限 | 有限 |
| 单元测试 | 119 个 | 较少 | 较少 |

---

### ✨ 核心特性

| 模块 | 说明 |
|------|------|
| 🔍 **指纹采集引擎** | 采集 15 个维度的浏览器指纹（UA、屏幕、Canvas、WebGL、字体、音频等） |
| 🎲 **指纹生成器** | 基于真实统计数据生成逼真随机指纹，支持 Chrome / Firefox / Safari / Edge + Windows / macOS / Linux / Android / iOS |
| 🛡️ **隐私检测器** | 8 项隐私风险检测（WebRTC 泄露、Canvas 指纹、WebGL 指纹等），4 级风险评级 |
| 📊 **指纹评分系统** | 13 维度加权评分（0-100），评估指纹唯一性和可追踪性 |
| 📝 **报告生成器** | 支持 Terminal（ANSI 彩色）、JSON、Markdown、HTML（内联 CSS 美观页面）4 种格式 |
| 📦 **批量生成** | 支持批量生成指纹配置，满足自动化测试需求 |

---

### 🚀 快速开始

#### 📦 安装

```bash
# 从 GitHub 克隆项目
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav

# 安装（零外部依赖，纯 Python 标准库）
pip install .
```

> ⚠️ **系统要求**：Python 3.8 及以上版本。无需安装任何第三方库。

#### 🎯 基本使用

```bash
# 扫描当前浏览器指纹
ghostnav scan

# 生成一个随机指纹
ghostnav generate

# 检测隐私风险
ghostnav detect

# 评估指纹唯一性评分
ghostnav score

# 生成完整报告（默认终端彩色输出）
ghostnav report

# 批量生成 10 个指纹
ghostnav batch 10
```

#### 🎨 指定输出格式

```bash
# JSON 格式输出
ghostnav report --format json

# Markdown 格式输出
ghostnav report --format markdown

# HTML 格式输出（美观响应式页面）
ghostnav report --format html --output report.html

# 生成指纹并保存为 JSON
ghostnav generate --format json --output fingerprint.json
```

#### 🌐 指定目标浏览器与操作系统

```bash
# 生成 macOS 上的 Safari 指纹
ghostnav generate --browser safari --os macos

# 生成 Windows 上的 Chrome 指纹
ghostnav generate --browser chrome --os windows

# 生成 Android 上的 Firefox 指纹
ghostnav generate --browser firefox --os android
```

---

### 📖 详细使用指南

#### CLI 命令一览

| 命令 | 说明 | 示例 |
|------|------|------|
| `ghostnav scan` | 扫描当前浏览器指纹 | `ghostnav scan --format json` |
| `ghostnav generate` | 生成随机指纹 | `ghostnav generate --browser edge` |
| `ghostnav detect` | 检测隐私风险 | `ghostnav detect --format html` |
| `ghostnav score` | 评估指纹唯一性 | `ghostnav score --output score.json` |
| `ghostnav report` | 生成完整报告 | `ghostnav report --format markdown` |
| `ghostnav batch <count>` | 批量生成指纹 | `ghostnav batch 50 --format json` |

#### 全局选项

| 选项 | 说明 | 可选值 | 默认值 |
|------|------|--------|--------|
| `--format` | 输出格式 | `terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output` | 输出文件路径 | 任意文件路径 | 标准输出 |
| `--browser` | 目标浏览器 | `chrome` / `firefox` / `safari` / `edge` | `chrome` |
| `--os` | 目标操作系统 | `windows` / `macos` / `linux` / `android` / `ios` | `windows` |

#### 📋 使用示例

**场景一：隐私自查**

```bash
# 全面检查当前浏览器的隐私风险，生成 HTML 报告
ghostnav detect --format html --output privacy-check.html
```

**场景二：指纹研究**

```bash
# 批量生成 100 个 Chrome on Windows 指纹，保存为 JSON
ghostnav batch 100 --browser chrome --os windows --format json --output batch.json
```

**场景三：自动化测试集成**

```bash
# 生成指纹并输出 JSON，方便脚本解析
ghostnav generate --format json --browser firefox --os linux
```

**场景四：完整报告**

```bash
# 生成包含指纹采集、隐私检测、唯一性评分的完整 Markdown 报告
ghostnav report --format markdown --output full-report.md
```

---

### 💡 设计思路与迭代规划

#### 🏗️ 设计理念

1. **零依赖哲学** — 纯 Python 标准库实现，不依赖 Playwright、Chromium 或任何第三方包，真正做到开箱即用。
2. **真实性优先** — 内置 60+ 真实浏览器指纹数据库，所有生成的指纹都基于真实市场统计数据，拒绝"一看就是假"的指纹。
3. **一致性保证** — 严格校验浏览器与操作系统的组合合法性（例如 Safari 不会出现在 Linux 上，Edge 不会出现在 iOS 上）。
4. **多格式输出** — Terminal 彩色输出方便调试，JSON 方便程序集成，Markdown 适合文档，HTML 适合分享与展示。

#### 📅 迭代规划

- [x] **v1.0.0** — 核心功能：指纹采集、生成、检测、评分、报告、批量生成
- [ ] **v1.1.0** — 增加浏览器指纹注入功能（配合 Selenium/Playwright 使用）
- [ ] **v1.2.0** — 增加指纹持久化与配置文件管理
- [ ] **v2.0.0** — 增加 GUI 界面与实时指纹监控面板
- [ ] **v2.1.0** — 增加代理指纹轮换与自动化测试框架集成

---

### 📦 安装与部署

#### 从源码安装

```bash
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav
pip install .
```

#### 使用 pip 直接安装

```bash
pip install ghostnav
```

#### 验证安装

```bash
ghostnav --version
# 输出: GhostNav v1.0.0
```

#### 运行测试

```bash
cd GhostNav
python -m pytest tests/ -v
# 119 个测试全部通过
```

---

### 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug、改进文档，还是提交 Pull Request。

#### 贡献流程

1. 🍴 Fork 本仓库
2. 🌿 创建特性分支：`git checkout -b feature/amazing-feature`
3. 💾 提交更改：`git commit -m '✨ Add amazing feature'`
4. 📤 推送分支：`git push origin feature/amazing-feature`
5. 🎉 提交 Pull Request

#### 代码规范

- 遵循 PEP 8 编码规范
- 所有新功能必须附带单元测试
- 提交信息使用 Conventional Commits 格式
- 确保所有 119 个现有测试通过后再提交

---

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<div align="center">

**Made with 👻 by [gitstq](https://github.com/gitstq)**

**如果觉得项目不错，欢迎 Star ⭐ 支持一下！**

</div>

---
---

## English

### 🎉 Introduction

GhostNav is a **zero-dependency** lightweight browser fingerprint disguise and privacy navigation CLI engine. It integrates fingerprint collection, generation, privacy detection, uniqueness scoring, and multi-format reporting into one powerful tool, empowering developers and privacy enthusiasts to take full control of the browser fingerprint landscape.

> 💡 **Why "GhostNav"?** Ghost stands for "invisible and traceless," while Nav stands for "Navigation." We want you to navigate the web like a ghost — leaving no trace behind.

#### 🆚 How We Compare

| Feature | GhostNav | CloakBrowser | FingerprintJS |
|---------|----------|-------------|---------------|
| External Dependencies | ❌ None | ✅ Playwright | ✅ NPM package |
| Runtime | CLI tool | Browser automation | JS SDK |
| Built-in Fingerprint DB | 60+ real fingerprints | Limited | Limited |
| Fingerprint Consistency | ✅ Strictly enforced | ⚠️ Partially enforced | N/A |
| Output Formats | 4 formats | 1-2 formats | JSON |
| Privacy Detection | 8 checks | Limited | Limited |
| Unit Tests | 119 tests | Fewer | Fewer |

---

### ✨ Core Features

| Module | Description |
|--------|-------------|
| 🔍 **Fingerprint Collector** | Collects browser fingerprints across 15 dimensions (UA, screen, Canvas, WebGL, fonts, audio, etc.) |
| 🎲 **Fingerprint Generator** | Generates realistic random fingerprints based on real statistical data. Supports Chrome / Firefox / Safari / Edge + Windows / macOS / Linux / Android / iOS |
| 🛡️ **Privacy Detector** | 8 privacy risk checks (WebRTC leak, Canvas fingerprint, WebGL fingerprint, etc.) with 4-tier risk rating |
| 📊 **Fingerprint Scorer** | 13-dimension weighted scoring (0-100) to evaluate fingerprint uniqueness and trackability |
| 📝 **Report Generator** | Supports 4 formats: Terminal (ANSI colored), JSON, Markdown, and HTML (inline CSS responsive page) |
| 📦 **Batch Generator** | Batch-generate fingerprint configurations for automated testing workflows |

---

### 🚀 Quick Start

#### 📦 Installation

```bash
# Clone from GitHub
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav

# Install (zero external dependencies, pure Python standard library)
pip install .
```

> ⚠️ **Requirements**: Python 3.8 or later. No third-party libraries needed.

#### 🎯 Basic Usage

```bash
# Scan current browser fingerprint
ghostnav scan

# Generate a random fingerprint
ghostnav generate

# Detect privacy risks
ghostnav detect

# Evaluate fingerprint uniqueness score
ghostnav score

# Generate a full report (default: colored terminal output)
ghostnav report

# Batch-generate 10 fingerprints
ghostnav batch 10
```

#### 🎨 Specify Output Format

```bash
# JSON output
ghostnav report --format json

# Markdown output
ghostnav report --format markdown

# HTML output (beautiful responsive page)
ghostnav report --format html --output report.html

# Generate fingerprint and save as JSON
ghostnav generate --format json --output fingerprint.json
```

#### 🌐 Specify Target Browser & OS

```bash
# Generate Safari fingerprint on macOS
ghostnav generate --browser safari --os macos

# Generate Chrome fingerprint on Windows
ghostnav generate --browser chrome --os windows

# Generate Firefox fingerprint on Android
ghostnav generate --browser firefox --os android
```

---

### 📖 Detailed Usage Guide

#### CLI Commands Overview

| Command | Description | Example |
|---------|-------------|---------|
| `ghostnav scan` | Scan current browser fingerprint | `ghostnav scan --format json` |
| `ghostnav generate` | Generate a random fingerprint | `ghostnav generate --browser edge` |
| `ghostnav detect` | Detect privacy risks | `ghostnav detect --format html` |
| `ghostnav score` | Evaluate fingerprint uniqueness | `ghostnav score --output score.json` |
| `ghostnav report` | Generate a full report | `ghostnav report --format markdown` |
| `ghostnav batch <count>` | Batch-generate fingerprints | `ghostnav batch 50 --format json` |

#### Global Options

| Option | Description | Values | Default |
|--------|-------------|--------|---------|
| `--format` | Output format | `terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output` | Output file path | Any file path | stdout |
| `--browser` | Target browser | `chrome` / `firefox` / `safari` / `edge` | `chrome` |
| `--os` | Target operating system | `windows` / `macos` / `linux` / `android` / `ios` | `windows` |

#### 📋 Usage Examples

**Scenario 1: Privacy Self-Check**

```bash
# Run a full privacy risk assessment and generate an HTML report
ghostnav detect --format html --output privacy-check.html
```

**Scenario 2: Fingerprint Research**

```bash
# Batch-generate 100 Chrome-on-Windows fingerprints, saved as JSON
ghostnav batch 100 --browser chrome --os windows --format json --output batch.json
```

**Scenario 3: Automated Testing Integration**

```bash
# Generate a fingerprint in JSON for easy script parsing
ghostnav generate --format json --browser firefox --os linux
```

**Scenario 4: Full Report**

```bash
# Generate a comprehensive Markdown report with fingerprint collection, privacy detection, and uniqueness scoring
ghostnav report --format markdown --output full-report.md
```

---

### 💡 Design Philosophy & Roadmap

#### 🏗️ Design Principles

1. **Zero-Dependency Philosophy** — Built entirely with the Python standard library. No Playwright, no Chromium, no third-party packages. Truly plug-and-play.
2. **Realism First** — An embedded database of 60+ real browser fingerprints. All generated fingerprints are based on actual market statistics — no "obviously fake" outputs.
3. **Consistency Guaranteed** — Strict validation of browser-OS combination legitimacy (e.g., Safari never appears on Linux; Edge never appears on iOS).
4. **Multi-Format Output** — Colored terminal output for debugging, JSON for programmatic integration, Markdown for documentation, and HTML for sharing and presentation.

#### 📅 Roadmap

- [x] **v1.0.0** — Core features: fingerprint collection, generation, detection, scoring, reporting, batch generation
- [ ] **v1.1.0** — Browser fingerprint injection (for use with Selenium/Playwright)
- [ ] **v1.2.0** — Fingerprint persistence and configuration file management
- [ ] **v2.0.0** — GUI interface and real-time fingerprint monitoring dashboard
- [ ] **v2.1.0** — Proxy fingerprint rotation and automated testing framework integration

---

### 📦 Installation & Deployment

#### Install from Source

```bash
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav
pip install .
```

#### Install via pip

```bash
pip install ghostnav
```

#### Verify Installation

```bash
ghostnav --version
# Output: GhostNav v1.0.0
```

#### Run Tests

```bash
cd GhostNav
python -m pytest tests/ -v
# All 119 tests pass
```

---

### 🤝 Contributing

We welcome and appreciate contributions of all forms — whether it's reporting a bug, improving documentation, or submitting a Pull Request.

#### How to Contribute

1. 🍴 Fork this repository
2. 🌿 Create a feature branch: `git checkout -b feature/amazing-feature`
3. 💾 Commit your changes: `git commit -m '✨ Add amazing feature'`
4. 📤 Push to the branch: `git push origin feature/amazing-feature`
5. 🎉 Submit a Pull Request

#### Code Standards

- Follow PEP 8 coding conventions
- All new features must include unit tests
- Use Conventional Commits format for commit messages
- Ensure all 119 existing tests pass before submitting

---

### 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<div align="center">

**Made with 👻 by [gitstq](https://github.com/gitstq)**

**If you find this project useful, please consider giving it a Star ⭐!**

</div>

---
---

## 繁體中文

### 🎉 專案介紹

GhostNav 是一款**零外部依賴**的輕量級瀏覽器指紋偽裝與隱私導航 CLI 引擎。它集指紋採集、指紋生成、隱私檢測、唯一性評分與多格式報告於一體，幫助開發者與隱私愛好者全面掌控瀏覽器指紋世界。

> 💡 **為什麼叫 GhostNav？** Ghost（幽靈）代表「無形無蹤」，Nav（Navigation）代表「導航」。我們希望你在網路世界中如幽靈般穿行，不留痕跡。

#### 🆚 與同類專案的差異

| 特性 | GhostNav | CloakBrowser | FingerprintJS |
|------|----------|-------------|---------------|
| 外部依賴 | ❌ 零依賴 | ✅ Playwright | ✅ NPM 套件 |
| 執行方式 | CLI 工具 | 瀏覽器自動化 | JS SDK |
| 內建指紋庫 | 60+ 真實指紋 | 有限 | 有限 |
| 指紋一致性 | ✅ 嚴格保證 | ⚠️ 部分保證 | N/A |
| 輸出格式 | 4 種 | 1-2 種 | JSON |
| 隱私檢測 | 8 項 | 有限 | 有限 |
| 單元測試 | 119 個 | 較少 | 較少 |

---

### ✨ 核心特性

| 模組 | 說明 |
|------|------|
| 🔍 **指紋採集引擎** | 採集 15 個維度的瀏覽器指紋（UA、螢幕、Canvas、WebGL、字型、音訊等） |
| 🎲 **指紋生成器** | 基於真實統計資料生成逼真隨機指紋，支援 Chrome / Firefox / Safari / Edge + Windows / macOS / Linux / Android / iOS |
| 🛡️ **隱私檢測器** | 8 項隱私風險檢測（WebRTC 洩露、Canvas 指紋、WebGL 指紋等），4 級風險評級 |
| 📊 **指紋評分系統** | 13 維度加權評分（0-100），評估指紋唯一性與可追蹤性 |
| 📝 **報告生成器** | 支援 Terminal（ANSI 彩色）、JSON、Markdown、HTML（內嵌 CSS 美觀頁面）4 種格式 |
| 📦 **批次生成** | 支援批次生成指紋配置，滿足自動化測試需求 |

---

### 🚀 快速開始

#### 📦 安裝

```bash
# 從 GitHub 複製專案
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav

# 安裝（零外部依賴，純 Python 標準函式庫）
pip install .
```

> ⚠️ **系統需求**：Python 3.8 及以上版本。無需安裝任何第三方函式庫。

#### 🎯 基本使用

```bash
# 掃描當前瀏覽器指紋
ghostnav scan

# 生成一個隨機指紋
ghostnav generate

# 檢測隱私風險
ghostnav detect

# 評估指紋唯一性評分
ghostnav score

# 生成完整報告（預設終端彩色輸出）
ghostnav report

# 批次生成 10 個指紋
ghostnav batch 10
```

#### 🎨 指定輸出格式

```bash
# JSON 格式輸出
ghostnav report --format json

# Markdown 格式輸出
ghostnav report --format markdown

# HTML 格式輸出（美觀響應式頁面）
ghostnav report --format html --output report.html

# 生成指紋並儲存為 JSON
ghostnav generate --format json --output fingerprint.json
```

#### 🌐 指定目標瀏覽器與作業系統

```bash
# 生成 macOS 上的 Safari 指紋
ghostnav generate --browser safari --os macos

# 生成 Windows 上的 Chrome 指紋
ghostnav generate --browser chrome --os windows

# 生成 Android 上的 Firefox 指紋
ghostnav generate --browser firefox --os android
```

---

### 📖 詳細使用指南

#### CLI 命令一覽

| 命令 | 說明 | 範例 |
|------|------|------|
| `ghostnav scan` | 掃描當前瀏覽器指紋 | `ghostnav scan --format json` |
| `ghostnav generate` | 生成隨機指紋 | `ghostnav generate --browser edge` |
| `ghostnav detect` | 檢測隱私風險 | `ghostnav detect --format html` |
| `ghostnav score` | 評估指紋唯一性 | `ghostnav score --output score.json` |
| `ghostnav report` | 生成完整報告 | `ghostnav report --format markdown` |
| `ghostnav batch <count>` | 批次生成指紋 | `ghostnav batch 50 --format json` |

#### 全域選項

| 選項 | 說明 | 可選值 | 預設值 |
|------|------|--------|--------|
| `--format` | 輸出格式 | `terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output` | 輸出檔案路徑 | 任意檔案路徑 | 標準輸出 |
| `--browser` | 目標瀏覽器 | `chrome` / `firefox` / `safari` / `edge` | `chrome` |
| `--os` | 目標作業系統 | `windows` / `macos` / `linux` / `android` / `ios` | `windows` |

#### 📋 使用範例

**情境一：隱私自查**

```bash
# 全面檢查當前瀏覽器的隱私風險，生成 HTML 報告
ghostnav detect --format html --output privacy-check.html
```

**情境二：指紋研究**

```bash
# 批次生成 100 個 Chrome on Windows 指紋，儲存為 JSON
ghostnav batch 100 --browser chrome --os windows --format json --output batch.json
```

**情境三：自動化測試整合**

```bash
# 生成指紋並輸出 JSON，方便腳本解析
ghostnav generate --format json --browser firefox --os linux
```

**情境四：完整報告**

```bash
# 生成包含指紋採集、隱私檢測、唯一性評分的完整 Markdown 報告
ghostnav report --format markdown --output full-report.md
```

---

### 💡 設計思路與迭代規劃

#### 🏗️ 設計理念

1. **零依賴哲學** — 純 Python 標準函式庫實現，不依賴 Playwright、Chromium 或任何第三方套件，真正做到開箱即用。
2. **真實性優先** — 內建 60+ 真實瀏覽器指紋資料庫，所有生成的指紋都基於真實市場統計資料，拒絕「一看就是假」的指紋。
3. **一致性保證** — 嚴格校驗瀏覽器與作業系統的組合合法性（例如 Safari 不會出現在 Linux 上，Edge 不會出現在 iOS 上）。
4. **多格式輸出** — Terminal 彩色輸出方便除錯，JSON 方便程式整合，Markdown 適合文件，HTML 適合分享與展示。

#### 📅 迭代規劃

- [x] **v1.0.0** — 核心功能：指紋採集、生成、檢測、評分、報告、批次生成
- [ ] **v1.1.0** — 增加瀏覽器指紋注入功能（配合 Selenium/Playwright 使用）
- [ ] **v1.2.0** — 增加指紋持久化與設定檔管理
- [ ] **v2.0.0** — 增加 GUI 介面與即時指紋監控面板
- [ ] **v2.1.0** — 增加代理指紋輪換與自動化測試框架整合

---

### 📦 安裝與部署

#### 從原始碼安裝

```bash
git clone https://github.com/gitstq/GhostNav.git
cd GhostNav
pip install .
```

#### 使用 pip 直接安裝

```bash
pip install ghostnav
```

#### 驗證安裝

```bash
ghostnav --version
# 輸出: GhostNav v1.0.0
```

#### 執行測試

```bash
cd GhostNav
python -m pytest tests/ -v
# 119 個測試全部通過
```

---

### 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是回報 Bug、改善文件，還是提交 Pull Request。

#### 貢獻流程

1. 🍴 Fork 此儲存庫
2. 🌿 建立特性分支：`git checkout -b feature/amazing-feature`
3. 💾 提交變更：`git commit -m '✨ Add amazing feature'`
4. 📤 推送分支：`git push origin feature/amazing-feature`
5. 🎉 提交 Pull Request

#### 程式碼規範

- 遵循 PEP 8 編碼規範
- 所有新功能必須附帶單元測試
- 提交資訊使用 Conventional Commits 格式
- 確保所有 119 個現有測試通過後再提交

---

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<div align="center">

**Made with 👻 by [gitstq](https://github.com/gitstq)**

**如果覺得這個專案不錯，歡迎 Star ⭐ 支持一下！**

</div>
