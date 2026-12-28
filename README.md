# 颊囊堵门 · Burrow

锹甲闯进草窝，母鼠忙着往嘴里塞麦子。等它鼓起双颊挡住洞口，锹甲才知道这顿饭另有用处。

**[看 18 秒正片](07_output/Burrow.mp4)　·　[打开 Blender 工程](01_project/Burrow.blend)　·　[编辑指引](01_project/README.md)　·　[分镜表](shotlist.csv)**

[下载完整工程及逐帧原图](https://github.com/Yunkai-Xiao/burrow-6178/archive/refs/tags/v1.0.0.zip) · [按镜下载或仅取审片包](https://github.com/Yunkai-Xiao/burrow-6178/releases/tag/v1.0.0)

![接住冲撞并推退锹甲](08_preview/contacts/S04.png)

Blender 4.5.18 LTS，1280 × 720，24 fps，432 帧，七镜，静音。H.264 是观看版，每镜的 16 位 RGB PNG 在 04_render 对应目录。仅编辑动画时可以单独打开主工程。

| 镜头 | 帧段 | 开始 | 观看 | 对照 |
|---|---:|---|---|---|
| S01 麦秆摇篮 | 1–48 | 0.0 秒 | [小样](08_preview/previews/S01.mp4) | [首中尾](08_preview/contacts/S01.png) · [重渲](08_preview/proof/S01.png) |
| S02 不速之客 | 49–108 | 2.0 秒 | [小样](08_preview/previews/S02.mp4) | [首中尾](08_preview/contacts/S02.png) · [重渲](08_preview/proof/S02.png) |
| S03 存粮 | 109–168 | 4.5 秒 | [小样](08_preview/previews/S03.mp4) | [首中尾](08_preview/contacts/S03.png) · [重渲](08_preview/proof/S03.png) |
| S04 接招 | 169–240 | 7.0 秒 | [小样](08_preview/previews/S04.mp4) | [首中尾](08_preview/contacts/S04.png) · [重渲](08_preview/proof/S04.png) |
| S05 顶上坡 | 241–312 | 10.0 秒 | [小样](08_preview/previews/S05.mp4) | [首中尾](08_preview/contacts/S05.png) · [重渲](08_preview/proof/S05.png) |
| S06 麦粒齐射 | 313–384 | 13.0 秒 | [小样](08_preview/previews/S06.mp4) | [首中尾](08_preview/contacts/S06.png) · [重渲](08_preview/proof/S06.png) |
| S07 窝里见 | 385–432 | 16.0 秒 | [小样](08_preview/previews/S07.mp4) | [首中尾](08_preview/contacts/S07.png) · [重渲](08_preview/proof/S07.png) |

## 重点审片位置

- 第 109–168 帧看装麦、鼓腮与转身。工程中的 Puff 控制骨驱动两个 Granary 形态键。
- 第 188–312 帧看接住冲撞和连续推行。另机位检查 [198 帧](08_preview/stills/paws-198.png)、[244 帧](08_preview/stills/paws-244.png)、[276 帧](08_preview/stills/paws-276.png)。[接触记录](08_preview/contact.csv)使用工程单位米。
- 第 326–357 帧看喷麦、甲虫翻转与落地。第 385 帧切回窝内，结尾三只幼崽在母鼠腹前睡着。

[检查范围与复验方法](08_preview/README.md) · [剪辑配方](05_edit/README.md) · [清单](manifest.json) · [创作与使用范围](rights/ORIGIN.md) · [文件附件](rights/ATTACHMENT.md)

审片分支 review 与轻量包包含全部工程、成片、核验和权属文件，省略 432 张逐帧大图。完整版本 v1.0.0 包含全部八个目录。完整解压后，在本目录执行 `python -B tools/verify.py` 核对帧序和全部清单文件的 SHA-256。多包版需将各 ZIP 解压至同一个父目录，合并为一个 Burrow 文件夹。
