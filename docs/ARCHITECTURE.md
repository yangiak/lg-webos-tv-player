# 架构基线

基于 `3ff4269`，2026-12-11。原作者 Tim-rppl 及 contributors；许可证见 [LICENSE](../LICENSE) 与 [NOTICE](../NOTICE.md)。本阶段未改变应用架构或业务功能。

## 运行模型

两个独立 webOS Web App，无 Node 服务、数据库或前端框架。通过普通 script 的加载顺序组装 `window.TV`，模块以 IIFE 隔离私有状态。设计画布为 1920×1080；`?preview` 仅缩放桌面预览，不模拟电视解码器或系统服务。配置默认空源。

| App | 入口 | App ID | 主要状态 |
|---|---|---|---|
| 影视点播 | webos-app/index.html → js/app.js | io.github.lgwebos.vod | tab/detail/player 路由栈、历史、收藏、设置 |
| 直播 | live-app/index.html → js/main.js | io.github.lgwebos.live | 当前频道/线路/引擎、列表、线路健康及广告记录 |

两个 appinfo.json 版本均为 1.0.0；各自存储独立。`live-app/shared.txt` 在打包临时目录从影视复制 hls.light.min.js、hls.js-LICENSE.txt、keys.js，不能把直播源码中缺少这些文件误判为运行时缺失。

```mermaid
flowchart TD
  Remote[遥控器 / 鼠标] --> Keys[keys.js / 焦点]
  Keys --> VOD[app.js / router / pages]
  Keys --> Live[main.js / live.js]
  VOD --> Data[MacCMS / match / 豆瓣插件]
  Data --> Net[net.js / fetch / 可选 JSON 代理]
  Live --> Channels[channels.js / M3U / 测速 / 广告识别]
  VOD --> VP[player.js]
  VP --> Media[hls.js MSE 或原生 video]
  Live --> Media
  Data --> Storage[localStorage 与内存缓存]
  Channels --> Storage
  Media --> Origin[直接访问媒体源]
```

## 点播调用链及资源归属

- core：util 管转义、图片队列；store 管设置及持久化；net 管请求/代理/缓存；keys 将原始键映射为动作；focus 管焦点；router 只管栈，不自动卸载页面。
- app.js 主导 tab 的 mount/unmount、详情覆盖层、播放器覆盖层、返回后的焦点恢复。底层页面通常保留挂载但通过 CSS 隐藏。
- data/maccms.js 解析苹果 CMS 列表、详情、播放线路；按组搜索并发、组内镜像顺序回退。match.js 按片名/年份/类型评分；ime.js 延迟加载字库。plugins.js 定义榜单/备用源接口，douban.js 提供榜单和海报兜底。
- ui/components.js 的 VirtualGrid 仅渲染焦点附近行；home 每行最多 20 海报，util 图片队列并发 8。dialog、toast、perf 分别管理弹窗、提示与可关闭诊断浮层。
- player.js 拥有 video、hls 实例、定时器、缓存 DOM 引用；mount 绑定事件，loadCurrentStream 重置故障候选并解析地址，attachSource 先销毁旧 hls。HLS 网络/媒体恢复有限重试，失败切其他线路、备用插件和其他站同名条目。
- 起播超时 15 秒；卡顿看门狗 8 秒微跳、再 12 秒重载、再 15 秒换源。前向缓冲 30 秒（最大 60）、后向 30 秒及 maxBufferSize 60MB 是 HLS 配置目标，并非整个电视进程的内存硬上限。
- 每 10 秒保存进度，每 60 秒尝试 PalmServiceBridge 防屏保。unmount 清定时器、移除 document/window 事件、销毁 HLS、pause/remove src/load 后清空 DOM；后台可见性只暂停和存进度，未销毁 HLS。

## 直播调用链及资源归属

- base.js 提供精简的存储/网络/转义/提示；channels.js 下载多个列表，合并标准频道名、过滤 blockedHosts、分组编号；缓存 12 小时，下载失败可用过期缓存。
- live.js mount 建立一个 video 和每秒 watch。换台先 stopVideo，等待 450ms 合并连续按键，再 rankLines 并行探测线路；预算 6 秒或首条有效线路后 700ms 收敛，不会取消已经发出的探测。
- startLine 生成 playToken 并销毁旧 HLS；12 秒起播超时、10 秒停滞重载一次再换线；状态 0 的清单失败和编解码失败可尝试原生引擎。HLS 前向 20 秒（最大 40）、后向 10 秒。
- 线路播放 8 秒后报告成功；每 30 秒再查广告。广告识别基于目录、同片段跨频道共享及 ENDLIST/VOD 标记，属于启发式规则。
- main.js 监听两种 visibilitychange。suspend 失效化播放/换台 token、停广告轮询及媒体；resume 重调当前台。模块没有 unmount；应用页预期常驻，后台遗漏与初始加载竞态见审查。

## 持久化与网络边界

影视历史上限 200、收藏 500、跳过配置 300、匹配记录 1000；持久缓存约 2MB，内存请求缓存每分钟按条目数保留 120。完整响应仍可占用较多堆；图片解码、MediaSource、worker 与 native decoder 不包含在上述缓存限制内。直播健康记录保存时裁到 600，广告及探测表另有未设上限问题。

JSON 请求可走 `proxyUrl/?url=...`；图片、预处理页面和媒体流并非全部走该代理。两个应用 `credentials: omit`，常见文本插入有 escapeHtml/textContent；这不等同于配置 schema、URL 信任边界或 CSP 已完善。Worker 是可选工具，不随 IPK 执行；它的现代 JS 不属于电视兼容目标。

## 工程边界和目标设备

Node 仅运行检查和测试，Python+Bash+tar 创建 Debian ar 结构 IPK。新增 CI 用 Ubuntu，校验先于双 App 构建；无需 npm 依赖安装。兼容检查使用当前 Node parser 加黑名单，无法证明所有 ES/API/CSS 均支持 Chromium 68。

LG C6H OLED 的 webOS、固件、UA、MSE/HEVC/音频能力均待测，不能从产品名推定。UGREEN DXP4800 NAS 尚未连接或部署；后续可提供受控测试流、受限代理和备份存放，当前应用直接连源，不依赖 NAS。实机项目见 [TV_TEST_PLAN](TV_TEST_PLAN.md)，操作见 [DEPLOYMENT](DEPLOYMENT.md)。
