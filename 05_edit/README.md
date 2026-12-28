# 剪辑与色彩

[剪辑表](../shotlist.csv) 采用首尾均包含的帧号，首帧对应 00:00:00:00，终帧对应 00:00:17:23。镜头在 Blender 中完成七机位切换。后期只按顺序编码，无转场、光流、字幕、额外滤镜或外部剪辑项目。16 位全范围 RGB PNG 转换成 BT.709 视频范围 8 位 YUV 4:2:0。精确核色以原图为准。

[assemble.py](assemble.py) 使用 Python 3.12、PyAV 18.0.0（含 libx264）、Pillow 10.4.0。请在项目根目录运行。首行使用新的输出目录，第二行只解码核对现有成片，逐帧检查时间戳及与原图缩小到 160×90 后的平均绝对差。

```text
python -B 05_edit/assemble.py ../another-cut
python -B 05_edit/assemble.py . --verify-only
```

可追加 --shot S04 或 --shot master 只处理一段或正片。程序会拒绝覆盖已有视频。
