<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Version-1.0.0-orange.svg" alt="v1.0.0" />
  <img src="https://img.shields.io/badge/Zero_Dependency-✓-success.svg" alt="Zero Dependency" />
  <img src="https://img.shields.io/badge/Local_First-🔒-informational.svg" alt="Local First" />
</p>

<p align="center">
  <b>PromptForge Studio</b> — AI Prompt 智能工程工作台
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

---

## 📸 项目截图 | 專案截圖 | Screenshots

> 📷 *截图即将上线，敬请期待！*
> 📷 *截圖即將上線，敬請期待！*
> 📷 *Screenshots coming soon — stay tuned!*

---

<a id="简体中文"></a>

# 🎉 项目介绍

**PromptForge Studio** 是一款面向 AI 时代的 **Prompt 智能工程工作台**，秉持 **本地优先（Local-First）** 和 **零外部依赖（Zero Dependency）** 的核心理念，为开发者、产品经理和 AI 从业者提供一站式的 Prompt 全生命周期管理方案。

### 解决什么问题？

在日常使用 ChatGPT、Claude、文心一言等大语言模型时，你是否也面临这些困扰：

- **Prompt 散落各处** — 笔记本、聊天记录、代码仓库到处都是，找不到也管不好
- **无法系统迭代** — 改了提示词却忘了之前的版本，不知道哪个效果更好
- **缺乏质量评估** — 凭感觉判断 Prompt 好坏，没有量化依据
- **团队协作困难** — 优秀的 Prompt 无法在团队中高效复用和沉淀

**PromptForge Studio** 正是为了终结这种混乱而生。

### 核心差异化优势

| 能力 | 说明 |
|------|------|
| 🎯 **内置质量评分引擎** | 多维度量化评估 Prompt 质量，告别"凭感觉" |
| 🧪 **A/B 测试框架** | 同一目标多个 Prompt 版本对比，数据驱动决策 |
| 📝 **Git 风格版本控制** | 每次修改自动记录，随时回溯任意历史版本 |
| 📚 **模板库** | 内置 8 套精选模板，开箱即用，覆盖开发、写作、数据分析等场景 |

---

# ✨ 核心特性

- 🖊️ **语法高亮编辑器** — 专为 Prompt 编写优化的编辑器，支持变量占位符高亮、实时预览，让编写体验如丝般顺滑
- 📝 **Git 风格版本控制** — 每次编辑自动生成版本快照，支持版本对比（Diff）、回滚和变更备注，Prompt 迭代有迹可循
- 🧪 **A/B 测试框架** — 为同一目标创建多个 Prompt 变体，记录每次测试的输出、评分和 Token 消耗，用数据说话
- 🎯 **质量评分引擎** — 从清晰度、具体性、结构化程度等多维度自动评估 Prompt 质量，给出改进建议
- 📚 **内置模板库** — 8 套精心设计的专业模板，涵盖代码审查、文本摘要、专业翻译、API 文档生成、数据分析报告、商务邮件、单元测试生成、SQL 查询构建
- ⚙️ **多模型配置** — 灵活配置不同 LLM 服务商的模型参数（温度、最大 Token 等），适配 OpenAI、Anthropic、国产大模型等各类 API
- 📤 **导入/导出** — 支持 JSON 和 Markdown 双格式导入导出，方便备份迁移和团队共享
- 🌙 **暗色主题 UI** — 精心打磨的暗色界面，长时间使用不疲劳，专业感拉满

---

# 🚀 快速开始

## 环境要求

- **Python 3.8** 或更高版本
- 无需安装任何第三方依赖（纯标准库实现）

## 一键启动

```bash
# 克隆项目
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio

# 直接运行（推荐）
python -m promptforge
```

启动后浏览器会自动打开 `http://localhost:8765`，即可开始使用。

## 通过 pip 安装

```bash
# 从本地源码安装
cd PromptForge-Studio
pip install .

# 安装后即可在任何位置使用
promptforge
```

## CLI 命令一览

```bash
# 启动 Web 工作台（默认端口 8765）
python -m promptforge

# 自定义端口和主机
python -m promptforge --port 9000 --host 0.0.0.0

# 不自动打开浏览器
python -m promptforge --no-browser

# 指定自定义数据库路径
python -m promptforge --db /path/to/custom.db

# 导出所有 Prompt 为 JSON
python -m promptforge export --format json -o prompts.json

# 导出为 Markdown 格式
python -m promptforge export --format markdown -o prompts.md

# 按分类导出
python -m promptforge export --format json --category development

# 从 JSON 文件导入 Prompt
python -m promptforge import -f prompts.json
```

---

# 📖 详细使用指南

## 📊 Dashboard 总览

登录后首先看到的是 **Dashboard 总览面板**，这里汇聚了你的 Prompt 工程核心数据：

- **Prompt 总数** — 当前管理的 Prompt 数量
- **版本总数** — 所有 Prompt 的历史版本总量
- **测试记录** — A/B 测试的累计次数
- **最近活动** — 最近的创建、编辑和测试操作记录

## ✏️ Prompt 增删改查

### 创建 Prompt

1. 点击左侧导航栏的 **「Prompt 管理」**
2. 点击 **「新建 Prompt」** 按钮
3. 填写以下信息：
   - **名称** — 给 Prompt 起一个有意义的名字
   - **分类** — 选择合适的分类（development / writing / data / communication / general）
   - **标签** — 添加便于检索的标签
   - **内容** — 编写你的 Prompt，使用 `{{变量名}}` 语法定义变量占位符
   - **描述** — 简要说明用途和使用场景

### 编辑与搜索

- 在列表页使用 **搜索框** 快速定位 Prompt
- 点击任意 Prompt 进入编辑页面，修改后自动保存新版本
- 支持按 **分类** 和 **标签** 筛选

### 删除

- 在编辑页面点击 **「删除」** 按钮
- 删除操作会连同该 Prompt 的所有版本和测试记录一并清除

## 📋 版本管理

PromptForge 为每个 Prompt 提供了 **Git 风格的版本控制**：

- **自动版本号** — 每次编辑自动递增版本号（v1, v2, v3...）
- **变更备注** — 编辑时可附上本次修改的说明
- **版本对比** — 并排查看任意两个版本的差异（Diff 视图）
- **一键回滚** — 发现新版本不如旧版本？一键恢复到任意历史版本

## 🧪 A/B 测试工作流

A/B 测试是 PromptForge 的核心亮点，帮助你用数据驱动的方式优化 Prompt：

1. **创建测试变体** — 为同一目标编写多个版本的 Prompt
2. **配置测试参数** — 选择测试用的模型、输入测试文本
3. **执行测试** — 记录每次测试的输出结果、Token 消耗、延迟和成本
4. **评分对比** — 对每个输出进行打分，横向对比各版本表现
5. **选出最优** — 基于数据选择最佳 Prompt 版本

## 🎯 质量评分说明

PromptForge 内置的 **质量评分引擎** 从以下维度评估 Prompt：

| 维度 | 评估内容 |
|------|----------|
| **清晰度** | 指令是否明确无歧义 |
| **具体性** | 是否包含足够的上下文和约束 |
| **结构化** | 是否使用了合理的格式和分段 |
| **完整性** | 是否覆盖了所有必要要素 |
| **变量使用** | 变量定义是否合理、命名是否清晰 |

评分结果以 **0-100 分** 呈现，并附带具体的改进建议。

## 📚 模板使用

PromptForge 内置了 **8 套专业模板**，覆盖常见场景：

| 模板名称 | 分类 | 用途 |
|----------|------|------|
| Code Review Assistant | 开发 | 全面审查代码质量、安全性和性能 |
| Text Summarizer | 写作 | 灵活配置风格和长度的文本摘要 |
| Professional Translator | 写作 | 保持语境和语气的专业翻译 |
| API Documentation Generator | 开发 | 从接口信息自动生成 API 文档 |
| Data Analysis Report | 数据 | 结构化的数据分析与洞察报告 |
| Professional Email Composer | 沟通 | 可配置语气的专业商务邮件 |
| Unit Test Generator | 开发 | 自动生成覆盖边界条件的单元测试 |
| SQL Query Builder | 数据 | 从自然语言需求构建优化 SQL 查询 |

使用方法：在模板库中浏览，点击 **「使用模板」** 即可基于模板创建自己的 Prompt。

## ⚙️ 模型配置

在 **模型配置** 页面管理你的 LLM 服务：

- **添加模型** — 填写服务商、API Key、模型 ID、API 地址
- **参数调优** — 设置温度（Temperature）、最大 Token 数等参数
- **设为默认** — 将常用模型标记为默认配置
- **多模型管理** — 同时配置多个模型，在 A/B 测试中灵活切换

## 📤 导入/导出

### 导出

```bash
# 通过 CLI 导出
python -m promptforge export --format json -o backup.json

# 通过 Web UI 导出
# 在「导入/导出」页面点击「Export JSON」或「Export Markdown」按钮
```

### 导入

```bash
# 通过 CLI 导入
python -m promptforge import -f backup.json

# 通过 Web UI 导入
# 在「导入/导出」页面粘贴 JSON 数据或上传 JSON 文件
```

> **提示**：定期导出备份是一个好习惯，确保你的 Prompt 资产安全无忧。

---

# 💡 设计思路与迭代规划

## 为什么选择本地优先？

- **数据隐私** — 你的 Prompt 是核心资产，不应存储在第三方服务器上
- **离线可用** — 无需网络连接即可管理、编辑和组织 Prompt
- **零成本运行** — 不依赖任何付费 API 或云服务，完全免费使用
- **极速响应** — 本地 SQLite 数据库，毫秒级读写，体验流畅

## 为什么追求零依赖？

- **安装即用** — `python -m promptforge` 一条命令启动，无需 `pip install` 一堆包
- **环境干净** — 不污染你的 Python 环境，不与其他项目产生依赖冲突
- **部署简单** — 复制即部署，无需配置复杂的运行环境
- **稳定可靠** — 仅依赖 Python 标准库，不受第三方包版本变更影响

## 未来规划

| 阶段 | 功能 | 状态 |
|------|------|------|
| v1.0 | 核心功能（编辑、版本、A/B、评分、模板） | ✅ 已完成 |
| v1.1 | LLM API 直接集成，在线测试 Prompt 效果 | 🔜 规划中 |
| v1.2 | 团队协作与共享，支持 Prompt 评审流程 | 🔜 规划中 |
| v1.3 | 插件系统，支持自定义评分维度和导出格式 | 🔜 规划中 |
| v2.0 | Prompt 市场，社区模板分享与下载 | 💡 构想中 |

---

# 📦 打包与部署指南

## 安装方式

### 方式一：直接运行（最简单）

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### 方式二：pip 安装（推荐日常使用）

```bash
cd PromptForge-Studio
pip install .

# 之后在任意位置直接运行
promptforge
```

### 方式三：Docker 部署（可选）

```bash
# 构建镜像
docker build -t promptforge-studio .

# 运行容器
docker run -d -p 8765:8765 -v promptforge-data:/app/data promptforge-studio
```

## 环境要求

| 项目 | 最低要求 | 推荐版本 |
|------|----------|----------|
| Python | 3.8+ | 3.10+ |
| 操作系统 | Windows / macOS / Linux | 任意 |
| 依赖包 | 无（零依赖） | — |
| 磁盘空间 | < 5 MB | — |

> PromptForge 使用 Python 标准库（`http.server`、`sqlite3`、`json` 等）实现全部功能，**无需安装任何第三方包**。

---

# 🤝 贡献指南

我们欢迎并感谢每一位贡献者！无论你是修复 Bug、添加新功能，还是改进文档，每一份贡献都让 PromptForge 变得更好。

## 提交 Pull Request

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 进行修改并编写测试
4. 确保所有测试通过：`python -m pytest tests/`
5. 使用 **Conventional Commits** 规范提交：
   - `feat: 添加新功能`
   - `fix: 修复 Bug`
   - `docs: 更新文档`
   - `refactor: 代码重构`
6. **Push** 并创建 Pull Request

## 报告 Issue

1. 先在 [Issues](https://github.com/gitstq/PromptForge-Studio/issues) 中搜索是否已有相同问题
2. 若没有，创建新 Issue，请包含：
   - **问题描述** — 清晰描述你遇到的问题
   - **复现步骤** — 详细说明如何复现
   - **期望行为 vs 实际行为**
   - **运行环境** — 操作系统、Python 版本等

## 开发环境搭建

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### 代码规范

- 遵循 **PEP 8** 编码规范
- 为公共函数添加 **docstring**
- 保持函数 **短小精悍**，单一职责
- 新功能务必编写 **单元测试**

---

# 📄 开源协议说明

本项目基于 **MIT License** 开源。

```
MIT License

Copyright (c) 2025 PromptForge Contributors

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

这意味着你可以 **自由使用、修改、分发** 本软件，包括用于商业用途。唯一的条件是保留版权声明和许可声明。

---

<p align="center">
  用 ❤️ 打造，为每一位 Prompt 工程师而生
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

---

<a id="繁體中文"></a>

# 🎉 專案介紹

**PromptForge Studio** 是一款專為 AI 時代打造的 **Prompt 智能工程工作台**，堅持 **本地優先（Local-First）** 與 **零外部依賴（Zero Dependency）** 的核心設計理念，為開發者、產品經理及 AI 實務工作者提供一站式的 Prompt 全生命週期管理方案。

### 解決什麼問題？

在日常使用 ChatGPT、Claude、文心一言等大型語言模型時，你是否也面臨這些困擾：

- **Prompt 散落各處** — 筆記本、聊天記錄、程式碼倉庫到處都是，找不到也管不好
- **無法系統性迭代** — 改了提示詞卻忘了之前的版本，不知道哪個效果更好
- **缺乏品質評估** — 憑感覺判斷 Prompt 好壞，沒有量化依據
- **團隊協作困難** — 優秀的 Prompt 無法在團隊中高效複用與沉澱

**PromptForge Studio** 正是為了終結這種混亂而生。

### 核心差異化優勢

| 能力 | 說明 |
|------|------|
| 🎯 **內建品質評分引擎** | 多維度量化評估 Prompt 品質，告別「憑感覺」 |
| 🧪 **A/B 測試框架** | 同一目標多個 Prompt 版本對比，數據驅動決策 |
| 📝 **Git 風格版本控制** | 每次修改自動記錄，隨時回溯任意歷史版本 |
| 📚 **模板庫** | 內建 8 套精選模板，開箱即用，涵蓋開發、寫作、資料分析等場景 |

---

# ✨ 核心特性

- 🖊️ **語法高亮編輯器** — 專為 Prompt 編寫優化的編輯器，支援變數佔位符高亮、即時預覽，讓編寫體驗如絲般順滑
- 📝 **Git 風格版本控制** — 每次編輯自動產生版本快照，支援版本對比（Diff）、回滾與變更備註，Prompt 迭代有跡可循
- 🧪 **A/B 測試框架** — 為同一目標建立多個 Prompt 變體，記錄每次測試的輸出、評分與 Token 消耗，用數據說話
- 🎯 **品質評分引擎** — 從清晰度、具體性、結構化程度等多維度自動評估 Prompt 品質，給出改進建議
- 📚 **內建模板庫** — 8 套精心設計的專業模板，涵蓋程式碼審查、文字摘要、專業翻譯、API 文件生成、資料分析報告、商務郵件、單元測試生成、SQL 查詢建構
- ⚙️ **多模型設定** — 彈性設定不同 LLM 服務商的模型參數（溫度、最大 Token 等），適配 OpenAI、Anthropic、國產大模型等各類 API
- 📤 **匯入/匯出** — 支援 JSON 與 Markdown 雙格式匯入匯出，方便備份遷移與團隊共享
- 🌙 **暗色主題 UI** — 精心打磨的暗色介面，長時間使用不疲勞，專業感滿分

---

# 🚀 快速開始

## 環境需求

- **Python 3.8** 或更高版本
- 無需安裝任何第三方依賴（純標準函式庫實作）

## 一鍵啟動

```bash
# 克隆專案
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio

# 直接執行（推薦）
python -m promptforge
```

啟動後瀏覽器會自動開啟 `http://localhost:8765`，即可開始使用。

## 透過 pip 安裝

```bash
# 從本地原始碼安裝
cd PromptForge-Studio
pip install .

# 安裝後即可在任何位置使用
promptforge
```

## CLI 指令一覽

```bash
# 啟動 Web 工作台（預設連接埠 8765）
python -m promptforge

# 自訂連接埠與主機
python -m promptforge --port 9000 --host 0.0.0.0

# 不自動開啟瀏覽器
python -m promptforge --no-browser

# 指定自訂資料庫路徑
python -m promptforge --db /path/to/custom.db

# 匯出所有 Prompt 為 JSON
python -m promptforge export --format json -o prompts.json

# 匯出為 Markdown 格式
python -m promptforge export --format markdown -o prompts.md

# 按分類匯出
python -m promptforge export --format json --category development

# 從 JSON 檔案匯入 Prompt
python -m promptforge import -f prompts.json
```

---

# 📖 詳細使用指南

## 📊 Dashboard 總覽

登入後首先看到的是 **Dashboard 總覽面板**，這裡彙整了你的 Prompt 工程核心資料：

- **Prompt 總數** — 目前管理的 Prompt 數量
- **版本總數** — 所有 Prompt 的歷史版本總量
- **測試記錄** — A/B 測試的累計次數
- **最近活動** — 最近的建立、編輯與測試操作記錄

## ✏️ Prompt 增刪改查

### 建立 Prompt

1. 點擊左側導覽列的 **「Prompt 管理」**
2. 點擊 **「新建 Prompt」** 按鈕
3. 填寫以下資訊：
   - **名稱** — 為 Prompt 取一個有意義的名字
   - **分類** — 選擇合適的分類（development / writing / data / communication / general）
   - **標籤** — 新增便於檢索的標籤
   - **內容** — 編寫你的 Prompt，使用 `{{變數名}}` 語法定義變數佔位符
   - **描述** — 簡要說明用途與使用場景

### 編輯與搜尋

- 在列表頁使用 **搜尋框** 快速定位 Prompt
- 點擊任意 Prompt 進入編輯頁面，修改後自動儲存新版本
- 支援按 **分類** 和 **標籤** 篩選

### 刪除

- 在編輯頁面點擊 **「刪除」** 按鈕
- 刪除操作會連同該 Prompt 的所有版本與測試記錄一併清除

## 📋 版本管理

PromptForge 為每個 Prompt 提供了 **Git 風格的版本控制**：

- **自動版本號** — 每次編輯自動遞增版本號（v1, v2, v3...）
- **變更備註** — 編輯時可附上本次修改的說明
- **版本對比** — 並排檢視任意兩個版本的差異（Diff 檢視）
- **一鍵回滾** — 發現新版本不如舊版本？一鍵恢復到任意歷史版本

## 🧪 A/B 測試工作流程

A/B 測試是 PromptForge 的核心亮點，幫助你用數據驅動的方式優化 Prompt：

1. **建立測試變體** — 為同一目標編寫多個版本的 Prompt
2. **設定測試參數** — 選擇測試用的模型、輸入測試文字
3. **執行測試** — 記錄每次測試的輸出結果、Token 消耗、延遲與成本
4. **評分對比** — 對每個輸出進行打分，橫向對比各版本表現
5. **選出最優** — 基於數據選擇最佳 Prompt 版本

## 🎯 品質評分說明

PromptForge 內建的 **品質評分引擎** 從以下維度評估 Prompt：

| 維度 | 評估內容 |
|------|----------|
| **清晰度** | 指令是否明確無歧義 |
| **具體性** | 是否包含足夠的上下文與約束 |
| **結構化** | 是否使用了合理的格式與分段 |
| **完整性** | 是否涵蓋了所有必要要素 |
| **變數使用** | 變數定義是否合理、命名是否清晰 |

評分結果以 **0-100 分** 呈現，並附帶具體的改進建議。

## 📚 模板使用

PromptForge 內建了 **8 套專業模板**，涵蓋常見場景：

| 模板名稱 | 分類 | 用途 |
|----------|------|------|
| Code Review Assistant | 開發 | 全面審查程式碼品質、安全性和效能 |
| Text Summarizer | 寫作 | 靈活配置風格與長度的文字摘要 |
| Professional Translator | 寫作 | 保持語境與語氣的專業翻譯 |
| API Documentation Generator | 開發 | 從介面資訊自動生成 API 文件 |
| Data Analysis Report | 資料 | 結構化的資料分析與洞察報告 |
| Professional Email Composer | 溝通 | 可配置語氣的專業商務郵件 |
| Unit Test Generator | 開發 | 自動生成涵蓋邊界條件的單元測試 |
| SQL Query Builder | 資料 | 從自然語言需求建構優化 SQL 查詢 |

使用方法：在模板庫中瀏覽，點擊 **「使用模板」** 即可基於模板建立自己的 Prompt。

## ⚙️ 模型設定

在 **模型設定** 頁面管理你的 LLM 服務：

- **新增模型** — 填寫服務商、API Key、模型 ID、API 位址
- **參數調校** — 設定溫度（Temperature）、最大 Token 數等參數
- **設為預設** — 將常用模型標記為預設設定
- **多模型管理** — 同時設定多個模型，在 A/B 測試中靈活切換

## 📤 匯入/匯出

### 匯出

```bash
# 透過 CLI 匯出
python -m promptforge export --format json -o backup.json

# 透過 Web UI 匯出
# 在「匯入/匯出」頁面點擊「Export JSON」或「Export Markdown」按鈕
```

### 匯入

```bash
# 透過 CLI 匯入
python -m promptforge import -f backup.json

# 透過 Web UI 匯入
# 在「匯入/匯出」頁面貼上 JSON 資料或上傳 JSON 檔案
```

> **提示**：定期匯出備份是一個好習慣，確保你的 Prompt 資產安全無虞。

---

# 💡 設計思路與迭代規劃

## 為什麼選擇本地優先？

- **資料隱私** — 你的 Prompt 是核心資產，不應儲存在第三方伺服器上
- **離線可用** — 無需網路連線即可管理、編輯與組織 Prompt
- **零成本運行** — 不依賴任何付費 API 或雲端服務，完全免費使用
- **極速回應** — 本地 SQLite 資料庫，毫秒級讀寫，體驗流暢

## 為什麼追求零依賴？

- **安裝即用** — `python -m promptforge` 一條指令啟動，無需 `pip install` 一堆套件
- **環境乾淨** — 不汙染你的 Python 環境，不與其他專案產生依賴衝突
- **部署簡單** — 複製即部署，無需設定複雜的執行環境
- **穩定可靠** — 僅依賴 Python 標準函式庫，不受第三方套件版本變更影響

## 未來規劃

| 階段 | 功能 | 狀態 |
|------|------|------|
| v1.0 | 核心功能（編輯、版本、A/B、評分、模板） | ✅ 已完成 |
| v1.1 | LLM API 直接整合，線上測試 Prompt 效果 | 🔜 規劃中 |
| v1.2 | 團隊協作與共享，支援 Prompt 評審流程 | 🔜 規劃中 |
| v1.3 | 外掛系統，支援自訂評分維度與匯出格式 | 🔜 規劃中 |
| v2.0 | Prompt 市集，社群模板分享與下載 | 💡 構想中 |

---

# 📦 打包與部署指南

## 安裝方式

### 方式一：直接執行（最簡單）

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### 方式二：pip 安裝（推薦日常使用）

```bash
cd PromptForge-Studio
pip install .

# 之後在任意位置直接執行
promptforge
```

### 方式三：Docker 部署（可選）

```bash
# 建置映像檔
docker build -t promptforge-studio .

# 執行容器
docker run -d -p 8765:8765 -v promptforge-data:/app/data promptforge-studio
```

## 環境需求

| 項目 | 最低需求 | 推薦版本 |
|------|----------|----------|
| Python | 3.8+ | 3.10+ |
| 作業系統 | Windows / macOS / Linux | 任意 |
| 依賴套件 | 無（零依賴） | — |
| 磁碟空間 | < 5 MB | — |

> PromptForge 使用 Python 標準函式庫（`http.server`、`sqlite3`、`json` 等）實作全部功能，**無需安裝任何第三方套件**。

---

# 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！無論你是修復 Bug、新增功能，還是改善文件，每一份貢獻都讓 PromptForge 變得更好。

## 提交 Pull Request

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 進行修改並編寫測試
4. 確保所有測試通過：`python -m pytest tests/`
5. 使用 **Conventional Commits** 規範提交：
   - `feat: 新增新功能`
   - `fix: 修復 Bug`
   - `docs: 更新文件`
   - `refactor: 程式碼重構`
6. **Push** 並建立 Pull Request

## 回報 Issue

1. 先在 [Issues](https://github.com/gitstq/PromptForge-Studio/issues) 中搜尋是否已有相同問題
2. 若沒有，建立新 Issue，請包含：
   - **問題描述** — 清晰描述你遇到的問題
   - **重現步驟** — 詳細說明如何重現
   - **期望行為 vs 實際行為**
   - **執行環境** — 作業系統、Python 版本等

## 開發環境建置

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 為公共函式新增 **docstring**
- 保持函式 **短小精悍**，單一職責
- 新功能務必編寫 **單元測試**

---

# 📄 開源協議說明

本專案基於 **MIT License** 開源。

```
MIT License

Copyright (c) 2025 PromptForge Contributors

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

這意味著你可以 **自由使用、修改、散布** 本軟體，包括用於商業用途。唯一的條件是保留著作權聲明與許可聲明。

---

<p align="center">
  用 ❤️ 打造，為每一位 Prompt 工程師而生
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

---

<a id="english"></a>

# 🎉 Project Introduction

**PromptForge Studio** is an **AI Prompt Engineering Workbench** built for the age of large language models. Designed around the core principles of **Local-First** and **Zero Dependency**, it provides developers, product managers, and AI practitioners with a comprehensive, one-stop solution for managing the entire Prompt lifecycle.

### What Problem Does It Solve?

If you work with ChatGPT, Claude, Gemini, or other LLMs regularly, you have probably run into these pain points:

- **Prompts scattered everywhere** — spread across notebooks, chat histories, and code repos with no central place to manage them
- **No systematic iteration** — you tweak a prompt but lose track of previous versions, with no clear way to tell which performs better
- **Lack of quality assessment** — judging prompt effectiveness by gut feeling, with no quantitative basis
- **Team collaboration friction** — great prompts cannot be efficiently shared and reused across a team

**PromptForge Studio** was built to put an end to this chaos.

### Key Differentiators

| Capability | Description |
|------------|-------------|
| 🎯 **Built-in Quality Scoring** | Multi-dimensional quantitative evaluation of prompt quality — no more guessing |
| 🧪 **A/B Testing Framework** | Compare multiple prompt variants side by side with data-driven decision making |
| 📝 **Git-style Version Control** | Every edit is automatically tracked — roll back to any historical version instantly |
| 📚 **Template Library** | 8 curated, ready-to-use templates covering development, writing, data analysis, and more |

---

# ✨ Core Features

- 🖊️ **Syntax-highlighted Editor** — An editor purpose-built for prompt authoring with variable placeholder highlighting and live preview
- 📝 **Git-style Version Control** — Automatic version snapshots on every edit, with diff view, rollback, and change notes so every iteration is traceable
- 🧪 **A/B Testing Framework** — Create multiple prompt variants for the same goal, log outputs, scores, and token consumption per test, and let the data decide
- 🎯 **Quality Scoring Engine** — Automatically evaluates prompts across clarity, specificity, structure, completeness, and variable usage, with actionable improvement suggestions
- 📚 **Built-in Template Library** — 8 professionally designed templates: Code Review, Text Summarizer, Professional Translator, API Doc Generator, Data Analysis Report, Email Composer, Unit Test Generator, and SQL Query Builder
- ⚙️ **Multi-model Configuration** — Flexibly configure parameters (temperature, max tokens, etc.) for different LLM providers — OpenAI, Anthropic, and other models
- 📤 **Import / Export** — Dual-format support for JSON and Markdown, making backup, migration, and team sharing effortless
- 🌙 **Dark Theme UI** — A polished dark interface designed for extended use without eye strain

---

# 🚀 Quick Start

## Prerequisites

- **Python 3.8** or later
- No third-party dependencies required (pure standard library)

## Launch in One Command

```bash
# Clone the repository
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio

# Run directly (recommended)
python -m promptforge
```

Your browser will automatically open `http://localhost:8765` and you are good to go.

## Install via pip

```bash
# Install from local source
cd PromptForge-Studio
pip install .

# Use from anywhere
promptforge
```

## CLI Reference

```bash
# Launch the web workbench (default port 8765)
python -m promptforge

# Custom port and host
python -m promptforge --port 9000 --host 0.0.0.0

# Disable auto-open browser
python -m promptforge --no-browser

# Custom database path
python -m promptforge --db /path/to/custom.db

# Export all prompts as JSON
python -m promptforge export --format json -o prompts.json

# Export as Markdown
python -m promptforge export --format markdown -o prompts.md

# Export by category
python -m promptforge export --format json --category development

# Import prompts from a JSON file
python -m promptforge import -f prompts.json
```

---

# 📖 Detailed Usage Guide

## 📊 Dashboard Overview

After launching, the **Dashboard** is your landing page. It gives you a high-level view of your prompt engineering activity:

- **Total Prompts** — the number of prompts currently managed
- **Total Versions** — the combined version history across all prompts
- **Test Records** — cumulative A/B test runs
- **Recent Activity** — latest creates, edits, and test operations

## ✏️ Prompt CRUD

### Creating a Prompt

1. Click **"Prompt Management"** in the left sidebar
2. Click the **"New Prompt"** button
3. Fill in the details:
   - **Name** — give the prompt a meaningful, descriptive name
   - **Category** — pick a category (development / writing / data / communication / general)
   - **Tags** — add tags for easy discovery
   - **Content** — write your prompt using `{{variable_name}}` syntax for placeholders
   - **Description** — briefly explain the purpose and intended use case

### Editing and Searching

- Use the **search box** on the list page to quickly locate prompts
- Click any prompt to open the editor; changes are automatically saved as a new version
- Filter by **category** and **tags**

### Deleting

- Click the **"Delete"** button on the editor page
- Deletion removes the prompt along with all its versions and test records

## 📋 Version Management

Every prompt in PromptForge comes with **Git-style version control**:

- **Auto-incrementing version numbers** — each edit bumps the version (v1, v2, v3...)
- **Change notes** — attach a description to every edit explaining what changed
- **Version diff** — side-by-side comparison of any two versions
- **One-click rollback** — new version not working out? Restore any previous version instantly

## 🧪 A/B Testing Workflow

A/B testing is the crown jewel of PromptForge, enabling data-driven prompt optimization:

1. **Create variants** — write multiple versions of a prompt for the same objective
2. **Configure test parameters** — select the model and input test text
3. **Run tests** — log each test's output, token consumption, latency, and cost
4. **Score and compare** — rate each output and compare variants side by side
5. **Select the winner** — choose the best-performing version based on data

## 🎯 Quality Scoring Explained

The **Quality Scoring Engine** evaluates prompts across these dimensions:

| Dimension | What It Measures |
|-----------|-------------------|
| **Clarity** | Are instructions unambiguous and easy to follow? |
| **Specificity** | Is there sufficient context and constraint definition? |
| **Structure** | Does the prompt use logical formatting and sectioning? |
| **Completeness** | Are all necessary elements covered? |
| **Variable Usage** | Are variables well-defined and clearly named? |

Scores range from **0 to 100**, accompanied by specific, actionable improvement suggestions.

## 📚 Template Usage

PromptForge ships with **8 professional templates** for common scenarios:

| Template | Category | Purpose |
|----------|----------|---------|
| Code Review Assistant | Development | Comprehensive code quality, security, and performance review |
| Text Summarizer | Writing | Flexible summarization with configurable style and length |
| Professional Translator | Writing | Context-aware, tone-preserving professional translation |
| API Documentation Generator | Development | Auto-generate API docs from endpoint details |
| Data Analysis Report | Data | Structured analysis with statistical insights and recommendations |
| Professional Email Composer | Communication | Tone-configurable professional business emails |
| Unit Test Generator | Development | Auto-generate unit tests with edge case coverage |
| SQL Query Builder | Data | Build optimized SQL queries from natural language requirements |

To use: browse the template library and click **"Use Template"** to create your own prompt based on it.

## ⚙️ Model Configuration

Manage your LLM services on the **Model Configuration** page:

- **Add a model** — enter provider, API key, model ID, and API base URL
- **Tune parameters** — set temperature, max tokens, and other model parameters
- **Set as default** — mark your most-used model as the default configuration
- **Multi-model management** — configure multiple models and switch between them during A/B tests

## 📤 Import / Export

### Export

```bash
# Export via CLI
python -m promptforge export --format json -o backup.json

# Export via Web UI
# Navigate to "Import/Export" and click "Export JSON" or "Export Markdown"
```

### Import

```bash
# Import via CLI
python -m promptforge import -f backup.json

# Import via Web UI
# Navigate to "Import/Export" and paste JSON data or upload a JSON file
```

> **Tip**: Make it a habit to export regular backups. Your prompt library is a valuable asset — keep it safe.

---

# 💡 Design Philosophy & Roadmap

## Why Local-First?

- **Data privacy** — your prompts are intellectual property and should never live on someone else's server
- **Offline-capable** — manage, edit, and organize prompts without any network connection
- **Zero cost** — no paid APIs or cloud services required, completely free to use
- **Blazing fast** — local SQLite database delivers millisecond-level reads and writes

## Why Zero Dependency?

- **One command to start** — `python -m promptforge` and you are up, no `pip install` marathon
- **Clean environment** — no pollution of your Python environment, no dependency conflicts
- **Simple deployment** — copy the files and you are done, no complex runtime setup
- **Rock-solid stability** — standard library only, immune to third-party package breakage

## Roadmap

| Phase | Feature | Status |
|-------|---------|--------|
| v1.0 | Core features (editor, versioning, A/B testing, scoring, templates) | ✅ Done |
| v1.1 | Direct LLM API integration for live prompt testing | 🔜 Planned |
| v1.2 | Team collaboration with shared workspaces and review workflows | 🔜 Planned |
| v1.3 | Plugin system for custom scoring dimensions and export formats | 🔜 Planned |
| v2.0 | Prompt marketplace for community template sharing | 💡 Concept |

---

# 📦 Packaging & Deployment

## Installation Methods

### Option 1: Run Directly (Simplest)

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### Option 2: pip Install (Recommended for Daily Use)

```bash
cd PromptForge-Studio
pip install .

# Run from anywhere
promptforge
```

### Option 3: Docker (Optional)

```bash
# Build the image
docker build -t promptforge-studio .

# Run the container
docker run -d -p 8765:8765 -v promptforge-data:/app/data promptforge-studio
```

## Requirements

| Item | Minimum | Recommended |
|------|---------|-------------|
| Python | 3.8+ | 3.10+ |
| OS | Windows / macOS / Linux | Any |
| Dependencies | None (zero dependency) | — |
| Disk Space | < 5 MB | — |

> PromptForge is built entirely with Python's standard library (`http.server`, `sqlite3`, `json`, etc.). **No third-party packages are required.**

---

# 🤝 Contributing Guide

We welcome and appreciate every contributor! Whether you are fixing a bug, adding a feature, or improving documentation, every contribution makes PromptForge better.

## Submitting a Pull Request

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and write tests
4. Ensure all tests pass: `python -m pytest tests/`
5. Commit using **Conventional Commits**:
   - `feat: add new feature`
   - `fix: fix bug`
   - `docs: update documentation`
   - `refactor: code refactoring`
6. **Push** and create a Pull Request

## Reporting Issues

1. Search [Issues](https://github.com/gitstq/PromptForge-Studio/issues) to check if the issue has already been reported
2. If not, create a new Issue including:
   - **Description** — a clear explanation of the problem
   - **Steps to reproduce** — detailed reproduction instructions
   - **Expected vs. actual behavior**
   - **Environment** — OS, Python version, etc.

## Development Setup

```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### Code Style

- Follow **PEP 8** conventions
- Add **docstrings** to all public functions
- Keep functions **focused and small** — single responsibility
- Write **unit tests** for all new features

---

# 📄 License

This project is released under the **MIT License**.

```
MIT License

Copyright (c) 2025 PromptForge Contributors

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

You are free to **use, modify, and distribute** this software, including for commercial purposes. The only requirement is to retain the copyright and license notices.

---

<p align="center">
  Crafted with ❤️ for every Prompt Engineer
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>
