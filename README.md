# 心绪随记 · mind-journal

随手记想法、insights 和心情的单页应用。尽量靠口述：iPhone 上用键盘自带的麦克风，电脑 Chrome 里有麦克风按钮。

线上地址：https://sirui0112.github.io/mind-journal/

## 数据存在哪

**这个仓库只有代码，不含任何日记内容。** 日记存在私有仓库 `sirui0112/mind-journal-data`，按月一个文件 `entries/YYYY-MM.json`。

- 每台设备第一次打开时点右上角的状态徽标，贴一个 **fine-grained token**（只勾 `mind-journal-data`，权限 `Contents: Read and write`）。token 只存在那台设备的 localStorage。
- 新记录和修改先进本机待上传队列（`mj.pending`），联网后自动推送；所以断网也能记。
- 改动只记差异字段，推送时先读最新文件再叠加、带 sha 写回，sha 冲突自动重试——手机、电脑和 Claude 同时改不会互相覆盖。

## 整理

页面只存原话。在 Claude Code 里说「整理日记」，Claude 用 `gh` 读出 `organized: false` 的记录，补上 `tags` / `mood` / `polished` 再写回。字段说明见数据仓库的 README。

## 开发

只有一个源文件 `index.html`，无依赖、无框架、无构建链。

```bash
python3 build.py              # 改完 index.html 后跑：把内容哈希写进 sw.js 缓存名
python3 -m http.server 8000   # 本地预览 http://localhost:8000/
python3 tools/make-icons.py   # 重画图标
```

部署：GitHub Pages，`main` 分支根目录，推上去就生效。

## PWA

Safari 打开 → 分享 → 添加到主屏幕。页面本体网络优先（联网永远最新），断网退回缓存。主屏应用没有刷新按钮，卡在旧版本时在设置里点「强制更新页面」。
