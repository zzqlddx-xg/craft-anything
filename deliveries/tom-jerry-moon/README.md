# 汤姆和杰瑞 · 海上月（小红书链接 → 原片 → 10 张 4K 复刻）

- 短链：https://xhslink.cn/o/2wsw4nH5b3k
- 解析后：https://www.rednote.com/discovery/item/6b152c8f0000000015025c81（笔记 ID `6b152c8f0000000015025c81`）
- 标题：谁懂啊！汤姆和杰瑞的治愈力！
- 文案：海上月是天上月，眼前人是心上人。
- 作者：居正智科人工智能科技

## 1. 原片：实际拿到 5 张

| # | 文件 | 宽×高 | 字节 | 画面 |
|---|---|---|---|---|
| 01 | `source/01.webp` | 1080×1935 | 151,784 | 晨光厨房，汤姆招手、杰瑞抱奶酪 |
| 02 | `source/02.webp` | 1080×2339 | 208,312 | 窗前木台，两人望海上弯月 |
| 03 | `source/03.webp` | 1080×2340 | 267,994 | 海边骑行，杰瑞在车筐看地图 |
| 04 | `source/04.webp` | 1080×2340 | 245,230 | 客厅落地灯下玩积木 |
| 05 | `source/05.webp` | 1080×2340 | 257,338 | 山顶云海牵手 |

笔记轮播界面显示 1/5，去重后就是这 5 张，没有第 6 张。

**质量限制（如实说明）**：这 5 张是小红书公开 CDN 的网页渲染图（webp），不是作者母版。
- 裸 token 地址（`.../notes_pre_post/<token>`）对数据中心 IP 一律 403（防盗链），只接受带
  `!nd_dft_wlteh_webp_3` 变换后缀的公开渲染图；`?imageView2/2/w/2560/format/png`、
  `ci.xiaohongshu.com`、`sns-img-bd/qc.xhscdn.com` 等更高分辨率变体全部 403/404。
- 笔记页本身对数据中心 IP 返回登录墙（`title=登录 - rednote`），所以 5 个图片地址是在
  公共页面上读到后写进下载脚本的固定清单，下载与校验在 GitHub Actions 中完成
  （`.github/workflows/tom-jerry-moon-download.yml`，`tools/wallpaper-job/download_tom_jerry_moon.py`）。
- 全套 5 张合计 1,130,658 字节，逐张 Pillow 解码通过，尺寸、字节、MD5 见 `source/source-manifest.json`。
- 没有绕过登录、权限或网络限制，未使用任何 Cookie 或账号凭据。

## 2. 复刻：10 张，4K

生成：以原片为参考图（每张都带 1–2 张原片作条件），一次一张独立生成，原生输出 704×1520；
再经 LapSRN x4 分块超分 → 重采样到 **2160×4664**（4K 宽度，保持原比例）→ 轻度锐化，
以 JPEG q95 / 4:4:4 输出。**这是超分放大，不是模型原生 4K 细节**，清单里同时记录了原生尺寸。

| 输出 | 对应参考 | 画面 |
|---|---|---|
| `images-4k/01.jpg` | 02 窗前望月 | 同款构图：室内窗台、纱帘、海上弯月与倒影 |
| `images-4k/02.jpg` | 01 厨房晨光 | 晨光厨房，汤姆伏地招手，杰瑞在洞口抱奶酪 |
| `images-4k/03.jpg` | 03 海边骑行 | 薄荷绿单车、车筐地图、海边日落 |
| `images-4k/04.jpg` | 04 客厅积木 | 落地灯、木块塔、棋盘、茶壶 |
| `images-4k/05.jpg` | 05 山顶牵手 | 背包、云海、日出牵手 |
| `images-4k/06.jpg` | 02 | 新场景：月下小舟，杰瑞提纸灯 |
| `images-4k/07.jpg` | 02 | 新场景：星空草地野餐 |
| `images-4k/08.jpg` | 02 | 新场景：屋顶天台看月亮 |
| `images-4k/09.jpg` | 04 | 新场景：雨夜窗边共披一条毯子 |
| `images-4k/10.jpg` | 05 | 新场景：海边灯塔提灯守夜 |

前 5 张贴近原片构图做同款复刻，后 5 张沿用同一角色、笔触、色盘和留白规则做新场景，
不是把原片裁切或换色。总预览见 `00-复刻总预览.jpg`。

## 3. 目录

- `source/`：5 张原片原始字节 + `source-manifest.json`（尺寸、字节、MD5、SHA-256、源 URL、质量说明）
- `native/`：10 张生成原生 PNG（704×1520），用于审计，不对外当成品
- `images-4k/`：10 张 4K 成品 JPEG（2160×4664）
- `output-manifest.json`：输出→参考映射、尺寸、字节、MD5、超分方式
- `00-复刻总预览.jpg`：10 张缩略总览
- `download-log.txt`：Actions 下载日志（含登录墙与防盗链的实测结果）

## 4. Google Drive

根目录两个独立文件夹（原片与复刻分开）：

- 原片：`汤姆杰瑞-海上月-原片5张-2026-12-06` — https://drive.google.com/drive/folders/1CMrbosZo6tDT8uppiMDaR2LlY7UMnulg
- 复刻：`汤姆杰瑞-海上月-复刻4K-10张-2026-12-06` — https://drive.google.com/drive/folders/1ls144_1LD5puMfObZ24M0F-QCI4zMB03

云端已全部传完并复验：原片文件夹 6 项（5 张原片 + 清单），复刻文件夹 12 项（10 张 4K + 总预览 + 清单），
重新列目录逐个比对文件名、字节与 md5_checksum，18 项与本地字节级一致。明细见 `cloud-status.json`。

两个文件夹均已共享给 `mqgg5630@gmail.com`（查看者），`list_permissions` 复核通过；未发送通知邮件。
