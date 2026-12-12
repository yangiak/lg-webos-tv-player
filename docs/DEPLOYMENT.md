# 构建与部署

本阶段只验证构建，不安装到电视、不部署 NAS、不配置私人片源。两个 App 仍是纯前端，服务器可选。MIT 和原作者署名见 LICENSE、NOTICE.md。

## 标准构建

从仓库根目录执行，Linux/macOS 或 Windows Git Bash/WSL，要求 Node.js 22、Python 3（命令 python3）、Bash、tar、du、awk、cp。构建不需要 npm install 或 ares-package。CI 使用 Ubuntu 24.04 自带 Python 3。

```bash
node tools/check-syntax.js
for t in test/*.test.js; do node "$t" || exit 1; done
mkdir -p dist
bash tools/build-ipk.sh webos-app dist
bash tools/build-ipk.sh live-app dist
python3 tools/verify-ipk.py dist/*.ipk
```

产物为 `dist/io.github.lgwebos.vod_1.0.0_all.ipk` 和 `dist/io.github.lgwebos.live_1.0.0_all.ipk`。脚本在临时目录组装共享文件，不往直播源码复制库。每个 IPK 包含 debian-binary、control.tar.gz、data.tar.gz；payload 位于 usr/palm/applications/<id>/。新增校验读取实际包内容，核对 manifest、脚本/CSS 引用、图标、共享文件字节、HLS 及许可证。

构建时间戳进入 ar/tar，当前不保证逐字节可复现。SHA256 用于标识一次构建的具体文件，不能期待本地与 CI 哈希相等。

## Windows 已观察到的差异

本机 `node` 命令是尚未配置版本的 nvm shim，验证使用 Codex bundled Node 的绝对路径；这不影响 Ubuntu CI。系统有 Python 3.13.5，但 python3 是商店占位符。Git Bash 中 Windows Python 无法读取嵌在 `-c` 字符串里的 `/c/...` 路径；可在独立终端的本次会话使用：

```bash
python3() { python "$@"; }
pwd() { builtin pwd -W; }
export -f python3 pwd
bash tools/build-ipk.sh webos-app
bash tools/build-ipk.sh live-app
python tools/verify-ipk.py ./*.ipk
```

此 workaround 只适用于 Git Bash+Windows Python，退出终端即失效；不要加入全局 profile。优先使用标准 Linux CI/WSL。`.gitattributes` 固定 shell/workflow/shared.txt 为 LF；旧检出若已是 CRLF，先保存自己的改动，再将这些文件改为 LF。不要重置用户工作区。首次接管的 shared.txt 已规范化。

## GitHub Actions

`.github/workflows/ci.yml` 监听 main/codex 分支 push、到 main 的 PR 及手动运行。validate 作业运行原检查和三个测试，失败即停止后续构建；build matrix 独立打包影视/直播、检查包内容、生成 SHA256SUMS，各自上传 `ipk-<app>-<commit>`，保留 14 天。缺产物视为失败。

只需要 contents:read，无 secrets、不使用 pull_request_target、checkout 不保存凭据。CI 不配置电视/NAS，不调用私人源。第三方 action 使用官方 v4 major tag；其 tag 仍可移动，后续可在独立维护 PR 固定完整 SHA。核对能力时参见 [checkout](https://github.com/actions/checkout)、[setup-node](https://github.com/actions/setup-node)、[upload-artifact](https://github.com/actions/upload-artifact)。

在 PR 的 Checks 确认三个作业成功，再到关联 Actions run 下载两个产物。工作流成功不证明 IPK 可安装、视频可解码或设备兼容。

## LG C6H OLED 实机部署（待执行）

1. 记录准确型号、固件/webOS、UA、网络与开发者模式状态，按 README 的 LG 官方链接安装 CLI、连接设备。设备 IP 和 Passphrase 只在本地使用，不写进仓库。
2. 备份现有影视配置/历史；CI 包使用空 sources.js，能安装不代表能播放。测试时在独立本地分支填写有权使用的受控源，避免把私人配置推到 GitHub。
3. 执行 ares-install，再 ares-launch；按实际包版本更新命令：

```bash
ares-install --device tv dist/io.github.lgwebos.vod_1.0.0_all.ipk
ares-install --device tv dist/io.github.lgwebos.live_1.0.0_all.ipk
ares-launch --device tv io.github.lgwebos.vod
ares-inspect --device tv --app io.github.lgwebos.vod
```

4. 直播用 `io.github.lgwebos.live`。执行 TV_TEST_PLAN，日志脱敏后记录在 HANDOVER。控制台预览不能代替真机。
5. 回退时保留上一已验证 IPK，先导出数据，再安装上一版本并复测；卸载可能丢失存储，不作为默认回退方式。兼容性或版本限制需实机确认。

## UGREEN DXP4800 NAS（待确认、未部署）

需要先盘点 UGOS 版本、架构/容器环境、内网 IP、存储路径与权限。建议角色是内网受控测试源和归档备份，不预设必须转码。以静态 HTTP 服务提供合法 HLS/MP4 测试素材，确认 MIME、Range、CORS（hls.js）、DNS/TLS；分别模拟断网、慢正文、404/503、master/variant/片段/密钥错误。限制 LAN 访问及管理端口，不开放任意 URL 代理。

仓库 cf-worker-proxy.js 是 Cloudflare Worker 示例，不能直接当 NAS 服务运行；P1-05 尚未修复，部署代理前必须做逐跳 allowlist 与资源限制。开发者模式续期令牌应留在受限本地路径，暂不设置自动续期或 NAS 定时任务。README 中的第三方片源/续期时长为上游记录，本阶段未重新验证。
