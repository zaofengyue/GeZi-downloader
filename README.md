# 鸽子下载（GeZi）

## 项目说明

本项目为自用二开的多网盘高速下载器，将原 Windows 桌面端 [GeZi-downloader](https://github.com/huaotem-bot/GeZi-downloader) 与安卓移植版 [GeZi-Android](https://github.com/Honest16888/GeZi-Android) 整合为**单仓库（Monorepo）**：

- **单一内核共享**：桌面端、手机端与无头 WebUI 共用 `src/` 下的核心协议与高并发分片下载引擎（支持分享解析、免转存直链、断点续传、边下边播、多账号管理）；
- **三端形态合一**：同时涵盖 **Windows 桌面版（WPF）**、**Android 手机版（APK）** 与 **Docker / NAS 无头 WebUI 版**；
- **精简与自动化**：移除了冗余历史文档、测试工程与繁杂的对外发布脚本，通过 GitHub Actions 一次构建自动递增版本号（起步 `v1.0.1`），直接将 Windows 免安装包与 Android 签名 APK 发布到同一个 Release。

---

## 一、三端形态与网盘支持

| 形态 | 技术栈 / 源码位置 | 产物 / 运行方式 | 支持网盘 |
| :--- | :--- | :--- | :--- |
| **Windows 桌面版** | WPF + .NET Framework 4.8 (x64)<br>`src/` | Releases 中的 `GeZi-vX.Y.Z-win-x64.zip`<br>解压运行 `GeZi-download.exe` | 夸克 / UC / 阿里云盘 / 迅雷云盘 |
| **Android 手机版** | .NET 8 for Android + 本地 WebView UI<br>`GeZi-Android/src/GeZi.Mobile/` | Releases 中的 `GeZi-vX.Y.Z-android.apk`<br>手机直接安装 | 夸克 / UC / 阿里云盘 / 迅雷云盘 / 百度网盘（测试中） |
| **Docker / NAS WebUI 版** | .NET 8 Headless (`49527` 端口)<br>`GeZi-Android/docker/` | `docker compose up -d --build`<br>支持 Linux x64 / ARM64 | 同手机版（复用同一套后端与前端 WebUI） |

### 网盘免转存与核心特性

| 网盘 | 免转存直链 | 说明 |
| :--- | :---: | :--- |
| **夸克网盘** | ✅ | 主力支持，三入口择优 + 过期自动重解析 |
| **UC 网盘** | ✅ | 与夸克同源后端，桌面端通过内置 OpenSSL 通道绕过 TLS 指纹拦截 |
| **阿里云盘** | ✅ | 支持 secp256k1 设备会话签名；免转存失败时自动降级转存并清理 |
| **迅雷云盘** | ⚠ 部分 | 分享条目自带直链时免转存，其余走转存 + 取链 |
| **百度网盘** | ⚠ 测试中 | 仅 Android / Headless 端包含，稳定性待持续验证 |

---

## 二、安装与使用

### Windows 桌面版
1. 前往 [Releases](https://github.com/zaofengyue/GeZi-downloader/releases) 下载最新 `GeZi-vX.Y.Z-win-x64.zip`。
2. 解压后进入 `GeZi/` 目录，双击 `GeZi-download.exe` 即可运行（Win10 1903+ / Win11 自带 .NET Framework 4.8）。
3. **升级方式**：直接解压新包覆盖原目录即可，用户配置与登录态（`GeZi.config.xml`、`GeZi.state.json`、`accounts/`）不会被覆盖。
4. **可选依赖**：边下边播需安装 VLC 播放器；内嵌登录依赖系统自带 WebView2 Runtime（缺失时可手动粘贴 Cookie/Token）。

### Android 手机版
1. 前往 [Releases](https://github.com/zaofengyue/GeZi-downloader/releases) 下载最新 `GeZi-vX.Y.Z-android.apk` 安装。
2. 首次启动按提示授予「所有文件访问」权限，默认保存目录为 `/storage/emulated/0/Download/GeZi`。

### Docker / NAS 无头 WebUI 版
在仓库内执行：
```bash
cd GeZi-Android/docker
docker compose up -d --build
```
启动后浏览器访问 `http://<设备IP>:49527`。

---

## 三、目录结构

```text
.
├── .github/workflows/build.yml   # 自动递增版本号，双端构建并发布到 Release
├── src/                          # Windows 桌面版源码与核心引擎（Core / Providers / DownloadEngine / Application / GeZi）
├── GeZi-Android/                 # Android 手机版 + 跨平台垫片（shims）+ Headless WebUI + Docker 配置
├── lib/                          # 固化托管依赖（HTTP/2 WinHttpHandler 等）
├── tools/package_release.py      # Windows 纯净白名单打包脚本
└── docs/handoff/REDLINES.md      # 核心开发避坑红线记录
```

---

## 四、云端自动构建与版本规则

工作流配置见 `.github/workflows/build.yml`：
- **触发方式**：推送至 `main` / `master`、推送 `v*` 标签，或在 Actions 页手动点击 **Run workflow**。
- **版本号自动递增**：自动扫描已有 `vX.Y.Z` 标签并按修订号 `+1`（从 `v1.0.1` 起步），同步写入 Windows `.exe`、压缩包名与 Android APK 版本号。
- **自动发布**：单次构建完成后直接将 `GeZi-vX.Y.Z-win-x64.zip` 与 `GeZi-vX.Y.Z-android.apk` 发布至同一个 GitHub Release，不保留冗余 Artifacts。

---

## 五、开源协议与致谢

本项目遵循 **GNU Affero General Public License v3.0 (AGPL-3.0)**，详见 [LICENSE](LICENSE) 与 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。

- 桌面端内核与基础架构源自 [huaotem-bot/GeZi-downloader](https://github.com/huaotem-bot/GeZi-downloader)
- Android 移植、跨平台垫片与 WebUI/Headless 模块源自 [Honest16888/GeZi-Android](https://github.com/Honest16888/GeZi-Android)（详见 `GeZi-Android/NOTICE`）
