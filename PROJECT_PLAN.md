# 项目计划

接管日期：2026-12-11（America/Chicago）。基线：`3ff426950b7842627849270ab0eacacc265dd9cf`。
维护仓库：yangiak/lg-webos-tv-player；上游：Tim-rppl/lg-webos-tv-player。

## 第一阶段：工程接管

- [x] 读取应用、工具、测试、配置、文档与许可证，建立架构和审查基线；文件清单见 docs/REPOSITORY_INVENTORY.md。
- [x] 创建独立分支 `codex/phase1-handover`。
- [x] 建立 AGENTS.md、计划、变更日志和五份接管文档。
- [x] 保留原 MIT License、Git 作者信息和第三方许可，新增分发署名。
- [x] 完成播放器生命周期、HLS 销毁、恢复、缓存及安全静态审查，P0/P1/P2 见 docs/CODE_REVIEW.md。
- [x] 新增自动语法检查、原有三项单元测试、双 IPK 构建和产物上传工作流。
- [x] 验证最终改动的双 IPK 及包内容；结果写入 HANDOVER.md。
- [x] 推送分支、建立 [PR #1](https://github.com/yangiak/lg-webos-tv-player/pull/1) 并核实远端 Actions 与两个上传产物（首次运行48933676101成功，后续文档提交结果见 PR Checks）。

## 后续阶段（未实施）

1. 按独立小 PR 修复审查 P1：完整请求超时、后台异步竞态、点播卡住监测、广告记录内存增长、代理重定向校验。先复现再修复。
2. 修复 P2：并发/响应大小上限、配置导入校验、兼容检查覆盖、第三方字库许可来源确认。
3. 在 LG C6H OLED 上执行 TV_TEST_PLAN.md，记录系统、UA、解码支持和 2 小时稳定性；不预设型号对应内核。
4. 根据实机网络需要评估 UGREEN DXP4800 NAS 静态测试源/受限代理/备份存放；先确认 UGOS、容器能力、地址、CORS/TLS 和访问控制。当前不部署服务。

## 验收口径

三个现有测试文件全部返回 0；现有语法检查返回 0；影视和直播 IPK 成功生成并检查归档、清单、共享文件及许可证；PR 中的 CI 成功且两个产物可见。源码业务、sources.js、App ID/版本及 hls.js 保持不变。实机通过需有设备日志和用例记录，不能用构建成功代替。
