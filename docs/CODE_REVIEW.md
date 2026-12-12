# 源码审查

日期：2026-12-11。定位均基于应用源码未改动的 `3ff426950b7842627849270ab0eacacc265dd9cf`。范围：两个播放器、网络、缓存、路由/可见性、共享 HLS、配置导入、可选代理和构建检查；全仓清单见 REPOSITORY_INVENTORY.md。

本阶段只记录，未修复以下运行时问题。结论以静态控制流为依据；未执行电视攻击验证、网络抓包或长时堆分析。无证据时不宣称漏洞可利用或实机一定崩溃。

一次性 Node VM mock 已复现 P1-01（响应头返回后 timer 被清除，正文保持 pending）与 P1-02（suspend 后延迟列表仍调用 rankLines）。没有修改原有三个测试；其他条目仍属静态分析，待专项回归和实机证据。

## 分级

- P0：已确认的严重安全事件、普遍不可用或不可逆数据损失，需要立即阻断。
- P1：明确控制流缺陷或高影响资源风险，应在稳定性迭代优先修复。
- P2：输入约束、测试覆盖、边界防护和条件性风险。

P0：**未发现有充分证据的问题**；这不是安全认证。P1 共 5 项，P2 共 4 项，均待修复/验证。

## P1

| 编号 | 位置（文件:行） | 触发、影响与建议 | 状态 |
|---|---|---|---|
| P1-01 | webos-app/js/core/net.js:60–66 | fetch 返回响应头就 clearTimeout，随后 res.text() 不再受超时保护。服务器迅速发头但正文不结束时，JSON/页面解析及故障切站 Promise 可永久 pending，并保留响应资源。保持计时直到 body 完成/失败，超时 abort；用“头成功、正文不返回”mock 验证。直播 base.js:32–52 的计时覆盖正文，可作对照。 | 待修复；可在 Node mock 复现 |
| P1-02 | live-app/js/live.js:624–649、654–661、205–206 | 初始/刷新列表未完成时应用转后台，suspend 不增加 loadToken；loadChannels 回调只检查 mounted/loadToken，仍可 tuneTo → startLine，后者不检查 suspended。后台可重新建 HLS/播放。后台定时器也未全停：watchTimer、numTimer、bannerTimer 保留，数字定时器可再调台。应使加载代次失效并在播放入口守卫 suspended，明确所有定时器归属。 | 待修复；需后台延迟列表测试 |
| P1-03 | webos-app/js/pages/player.js:265–269、965–966、148–150 | loadedmetadata 清掉起播计时器，但其只代表元数据可读；watch 在 video.paused 时直接跳过。若 play() 拒绝或只到 metadata 后停在 paused/readyState 1，既无 error 也无 playing，播放器可能永久加载。应以 playing/有效进度结束起播保护，并把 play rejection 纳入有界恢复。 | 待修复；需事件序列测试 |
| P1-04 | live-app/js/channels.js:528、599–606、615–627 | seenSegs 每个新媒体片段都存一项；每 30 秒广告检查会持续增加，既无 TTL 也无容量限制；adDirs 同样可增长。多台长时播放导致堆和持久化负担上升，OOM 尚未实测。建议时间窗口+容量淘汰，并在 clearHealth 明确清除会话表；用持续变化片段验证条目上限。 | 待修复；2 小时/长时压力验证待执行 |
| P1-05 | tools/cf-worker-proxy.js:52–54、68–76 | 只检查初始目标 host，fetch 使用默认跟随重定向。允许域名若有可控外跳，可越过 allowlist 访问名单外目标；是否能触及私网由运行平台约束，未验证。Worker 当前未部署。应手动跟随有限跳数、逐跳校验协议/host，限制方法、超时和响应体；用允许域名→禁止域名 302 测试。 | 待修复；部署前处理 |

## P2

| 编号 | 位置（文件:行） | 触发、影响与建议 | 状态 |
|---|---|---|---|
| P2-01 | live-app/js/channels.js:654–667、692–708；webos-app/js/core/net.js:66 | probeCache 的 TTL 只判断是否复用，不删除过期项；rankLines 同时探测所有线路，budget 到期不取消请求；请求正文大小无上限。超大/恶意 M3U 或多源响应会造成突发内存与带宽压力。建议并发队列、取消/代次归属、字节/线路上限及缓存淘汰。 | 待修复；数据规模相关 |
| P2-02 | webos-app/js/core/store.js:497–513；webos-app/js/pages/settings.js:441–449、480–483 | importAll 仅浅校验对象，设置字段/skip 数据无 schema、版本迁移与大小限制；新增源和代理仅判断非空。导入畸形 homeRows/sources 后可能渲染异常或访问非预期地址。当前需用户输入/导入，未证实远程注入。建议字段白名单、类型/大小/URL 校验和原子导入；敏感备份勿公开。 | 待修复 |
| P2-03 | tools/check-syntax.js:22–30、61、73 | 当前 Node vm.Script 不模拟 Chromium 68；黑名单覆盖不全，去注释早于去字符串可能破坏 URL 后的检测；带 g 的正则跨文件 test 会保留 lastIndex。vendor 只做当前 Node 解析。不能把检查成功写成 Chromium 68 完全验证。后续补解析器/特性集测试及实机回归，避免仅扩大黑名单就声称完整支持。 | 待补强；现有检查原样保留 |
| P2-04 | webos-app/js/data/pinyin-dict.js:1；tools/reorder-pinyin-dict.js:10；README.md 致谢与许可 | 字库声明来自 mozillazg/pinyin-data（MIT），仓库未附该数据项目的完整许可副本和精确输入版本。第一阶段保留全部声明，不凭空补作者/年份。下次分发字库更新前确认来源 revision、生成链和所需完整许可文本。hls.js 1.5.20 及现有 Apache 声明已保留，未做 CVE 清单审计。 | 待核实来源 |

## 已有保护与局限

点播 destroyHls（player.js:218）在 attachSource、failover、showError、unmount 调用，fatal 回调检查 instance===hls。unmount（:1038）清五类 timer、移除可见性监听、释放媒体和 DOM；并非“没有销毁 HLS”。不过 item/homeItem/failQueue 等模块引用仍保留到下次加载，旧页面请求未取消；保留量与实际泄漏需堆快照确认。

直播 destroyHls（live.js:133）集中在 stopVideo，startLine 通过 playToken 过滤旧 HLS fatal；suspend 同时增加 playToken/tuneToken。已有防护未覆盖 P1-02 的列表代次。点播后台只 pause（player.js:870–875），没有停止 HLS 下载/防屏保 interval，属于待测资源策略；无真实电视数据时不单独认定为内存泄漏。

网络请求使用 credentials:omit，MacCMS 播放地址及直播解析入口限制 HTTP(S)，大多动态文本经 escapeHtml/textContent，未发现已证实的远程脚本注入路径。App 的宽泛跨域设置、无 CSP、明文 HTTP 源仍构成信任边界；不应把任意第三方片源当可信内容。更改 CSP 需验证 inline handler、HLS worker 与电视接口，第一阶段不改。

## 后续复现顺序

先 P1-01 mock 正文悬挂与 P1-02 后台延迟回调，再测 P1-03 metadata/paused 和 P1-04 长时片段；代理重定向在任何部署前测试。每项修复独立 PR，维护本表状态和 HANDOVER.md。原有三项单元测试仅覆盖拼音、片名匹配、播放地址解析，不覆盖播放器 DOM/MSE/电视生命周期。
