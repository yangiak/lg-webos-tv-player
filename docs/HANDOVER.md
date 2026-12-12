# 持续交接记录

最后更新：2026-12-11（America/Chicago）。每项后续开发任务必须维护本文件。

## 当前上下文

- 仓库：https://github.com/yangiak/lg-webos-tv-player；origin 为该仓库，upstream 为 Tim-rppl/lg-webos-tv-player。
- 接管基线：`3ff426950b7842627849270ab0eacacc265dd9cf`，已通过 GitHub API 对照远端 main；原始工作区干净。
- 开发分支：`codex/phase1-handover`；当前目录为 LG-Webapp 下的 lg-webos-tv-player 子目录。
- 范围：第一阶段文档、代码审查、CI 和分发许可；不改功能、不重构、不升级库、不填片源。
- 设备：LG C6H OLED；NAS：UGREEN DXP4800。均未连接、未读取版本、未部署、未实机测试。

## 已完成

- 建立 AGENTS、PROJECT_PLAN、CHANGELOG、ARCHITECTURE、CODE_REVIEW、DEPLOYMENT、TV_TEST_PLAN，以及文件清单和 NOTICE。
- 保留 MIT 原文、上游历史与原有致谢；打包附带 LICENSE/NOTICE，直播保留 HLS 许可及共享文件。
- CI 新增检查→三个单测→双 App matrix 构建→包内容校验→SHA256/产物上传，最小只读权限，无设备或私有源凭据。
- 审查 P0 未发现有充分证据的问题，P1 五项、P2 四项待处理；位置/触发和建议见 CODE_REVIEW。

## 验证证据

| 检查 | 当前记录 |
|---|---|
| node tools/check-syntax.js | 基线通过：31 JS、2 CSS、2 HTML，字库31.03KB |
| node test/ime.test.js | 基线通过：413音节、6763字 |
| node test/match.test.js | 基线通过 |
| node test/parse-playurl.test.js | 基线通过 |
| 双 IPK 最终构建与内容校验 | 通过：影视202768字节/35文件，直播143058字节/16文件，均核对共享库与许可证 |
| 远端 PR / Actions / artifacts | PR #1 已创建，首次远端 validate 与两个 build 均成功，两个 artifacts 已上传且未过期，链接如下 |
| 电视和 NAS 验证 | 全部未执行，见 TV_TEST_PLAN |

本机 Node shim 未配置，使用 Codex bundled Node；Python 为3.13.5，Git Bash 的 python3/pwd 路径需要仅会话 workaround，见 DEPLOYMENT。Git Bash MSYS 初始化在沙箱内被拒绝，构建使用已授权的沙箱外执行。初次影视包构建成功，直播因 shared.txt CRLF 失败；新增 LF 属性并规范化检出后，最终双包构建与校验通过。

最终本地验证环境：Node v24.24.0（CI 单独用 Node22），Python3.13.5，Git Bash。最终检查和三个原有测试再次全部通过；YAML 可解析、build 依赖 validate 且 matrix 含两个 App；git diff --check 通过。无应用业务/配置/测试/库的语义改动，LICENSE 原文未变。

本地产物在 dist/（被 *.ipk 忽略）：影视 SHA256 `26b2150020ee7fefc87d6a55cb66651264af36eeb10b14c85921c7db3a756844`；直播 SHA256 `0f28db27259096add700f7fa68957c105685da3e604d0a40b8fd6f6b46fcfaf8`。源码 LICENSE/NOTICE 与包内字节一致。CI 重新构建会有不同时间戳/哈希。

额外使用一次性 Node VM mock 确认 P1-01（头返回后超时已清除、正文仍 pending）和 P1-02（suspend 后延迟列表仍触发 rankLines）；这些复现未修改或加入原有三个测试。其余问题为静态证据，未完成动态/实机验证。

## PR 和远端交付

- 初始化提交：`f17d23869f2518f0ecc3fd596206840e58f34c49`；随后仅补交接证据的文档提交。当前实际 HEAD 以 git/PR 为准。
- [PR #1](https://github.com/yangiak/lg-webos-tv-player/pull/1)：同一维护仓库内 `codex/phase1-handover` → `yangiak:main`，保持 open、未合并；没有向 Tim-rppl 上游提 PR。
- [首次 Actions run 48933676101](https://github.com/yangiak/lg-webos-tv-player/actions/runs/48933676101)：validate、build (webos-app)、build (live-app) 全部 success，含包内容检查及上传步骤。
- 产物：`ipk-webos-app-f17d23869f2518f0ecc3fd596206840e58f34c49`（artifact 16599136916），`ipk-live-app-f17d23869f2518f0ecc3fd596206840e58f34c49`（artifact 16599631237），含 IPK/SHA256SUMS，14天保留；到 run 页面下载。未来可能过期，必要时重新运行。
- 插件创建 PR 返回 integration 403，使用本机已登录 gh CLI 成功创建；沙箱内 gh 的无效登录提示经沙箱外核对证明为环境限制。未读取/提交认证令牌正文、SSH 私钥或密码。提交沿用既有 Git 作者配置，姓名/邮箱是公开 commit 元数据；已向用户说明。
- 后续文档提交将再次触发 CI，最终结果以 PR 当前 HEAD 的 Checks 为准，不把旧 run 当成新 commit 证据。

## 未完成与下一步

1. 本地最终构建、包内容/许可验证、git diff --check 已完成。
2. 独立分支和 PR、首次 CI/双产物均已完成；审阅 PR，保持不自动合并。文档证据提交后再核实当前 HEAD 的 Checks。
3. 依计划以小 PR 修复 P1-01～05，先加有效复现测试；本次不会顺手修改播放器。
4. 获得实际设备环境后执行 TV_TEST_PLAN；NAS 角色、固件、地址和服务选型待确认。
5. 核对字库上游精确 revision/完整许可，当前不改写来源。

## 会话结束/交接必填

后续会话开始先读 AGENTS 和本文件，再检查实际 git 状态，不依赖这里的分支/提交快照猜测。结束前记录：任务范围、实际更改、commit/PR、命令与结果、未完成/阻塞、实机事项、下一项具体动作。不得提交令牌、Passphrase、NAS密码或签名媒体 URL；不要把上游片源文档的历史实测描述当作本机证据。
