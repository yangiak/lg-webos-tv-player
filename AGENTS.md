# 项目协作约定

## 每次会话

1. 先读本文件、docs/HANDOVER.md、PROJECT_PLAN.md 和 docs/CODE_REVIEW.md；检查 git status、当前分支及远端基线。
2. 在独立开发分支上工作，通过 Pull Request 交付；不直接提交 main，不改写上游历史。
3. 每项开发任务完成或中断前，必须更新 docs/HANDOVER.md，记录变更、验证命令/结果、未完成工作、阻塞、实机状态及下一步。后续会话不得省略。
4. 维护 PROJECT_PLAN.md、CHANGELOG.md；修复审查问题时更新编号与证据，不把静态分析写成实机通过。

## 不变量

- 保留 LICENSE 的 MIT 原文、NOTICE.md、Tim-rppl 及第三方作者署名。
- 保留两个独立 App、原生 HTML/CSS/JavaScript、window.TV + IIFE 架构和 Chromium 68 下限。
- 应用代码不得引入可选链、空值合并、模块脚本、flex gap 等不兼容特性；构建工具运行环境与电视运行环境分开判断。
- 第一阶段只允许接管文档、审查、CI、打包与署名保障；不改业务功能、不大规模重构、不自动替换片源、不升级 hls.js。
- 目标 LG C6H OLED；型号不能证明 webOS/Chromium 版本，必须实测记录。UGREEN DXP4800 NAS 为可选辅助服务器，当前无后端依赖。
- 不提交电视密钥、开发者模式令牌、NAS 凭据、私有片源签名、个人备份、日志中的敏感 URL。CI 使用仓库空片源配置，不连接实机或 NAS。

## 必须执行的检查

仓库根目录，Node.js 22、Python 3、Bash/tar（CI 使用 Ubuntu）：

```bash
node tools/check-syntax.js
for t in test/*.test.js; do node "$t" || exit 1; done
mkdir -p dist
bash tools/build-ipk.sh webos-app dist
bash tools/build-ipk.sh live-app dist
python3 tools/verify-ipk.py dist/*.ipk
git diff --check
```

任何测试失败都必须让流程失败；不能使用 `|| break` 掩盖失败。检查脚本通过只代表其覆盖规则通过，不能替代 Chromium 68 或电视测试。播放器修复应补充能够复现问题的生命周期/网络测试，并执行 docs/TV_TEST_PLAN.md 对应用例。
