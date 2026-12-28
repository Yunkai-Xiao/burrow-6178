# 《颊囊堵门》工程操作

在 Blender 4.5.18 LTS 中直接打开 [Burrow.blend](Burrow.blend)。只打开工程无需运行脚本、安装插件或加载外部库。时间轴 1–432，24 fps，METRIC，Unit Scale 1.0。角色比例经过夸张，场景单位不代表仓鼠实际体长。

## 从第 205 帧试改

1. 拖至第 205 帧，用数字小键盘 0 返回相机。界面默认隐藏叠加层，可点视口右上角的双圆图标重新开启。打开骨架对象的 In Front 便于选择。
2. 在 CH_Maple 中选中 Maple，进入姿态模式。选 Hand-1 或 Hand1，平移可改变掌心位置。Ankle-1 和 Ankle1 控制双节后腿 IK。手臂外形、前掌、脚步按表演分别设帧。大改时应同步修改 Sleeve、掌骨和脚部曲线，或修改生成脚本再导出。
3. 选 Puff 骨，调姿态空间 X 位移。0 为收起，1 为鼓满。该值驱动两侧 Cheek 的 Granary 形态键和胡须、腮红偏移。移动 Face 可带动耳朵和脸。Pip1、Pip2、Pip3 分别控制三只幼崽。
4. CH_Scarab 中的 Miso 控制锹甲。Head 下挂头盾 Shield 和左右大颚，WingL / WingR 控制鞘翅。六条腿由髋骨和独立动画部件组成。外壳、肢节与五官以分件骨骼父子关系绑定。腿部、前臂和颗粒还有对象级关键帧。关键动作已逐帧烘成曲线，改一帧时留意前后帧。
5. 在 CAM_Coverage 选 S04_Stand。镜头由相机位置、旋转、焦距和景深焦点共同决定。相机切换由时间轴标记管理。第 313 帧切至独立麦田布景，第 385 帧切回地洞。不要跨这两处切点对角色位置进行全局平滑。

建议另存副本后试改。恢复原始动作可重开主文件。掌面接触由生成时的共用运动轨迹算出，已写入关键帧。修改单个骨骼不会自动调整另一个角色。

## 渲染

正片为 Cycles、48 采样、4 次反弹上限、OpenImageDenoise、AgX Medium High Contrast。低采样预览阶段也使用了 EEVEE，切到 EEVEE 可看 32 采样预览。最终以 Cycles 输出为准。主场景使用 GPU，在没有兼容显卡的机器上可将设备切为 CPU。保存路径为相对路径 //../04_render/Take_。按镜号输出请在项目根目录执行以下命令，命令中的 blender 指向 Blender 4.5.18。

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/render.py -- 01_project/Burrow.blend ../test-render 1-5 205
blender -b --factory-startup --disable-autoexec 01_project/Burrow.blend --python-exit-code 1 -P tools/rig_check.py -- ../edit-check
blender -b --factory-startup --disable-autoexec 01_project/Burrow.blend --python-exit-code 1 -P tools/detail.py -- ../detail-check
```

渲染器支持断点续渲。改场景后请使用新的空输出目录，已有同名图将被跳过。核验程序会在内存试改控制骨，不另存主文件。

## 从构造代码重建

[rebuild.py](rebuild.py) 保留本片的造型、材质、布景、表演、机位、照明和随机种子。使用独立后台进程创建新文件。请勿在已有未保存工作的交互会话运行，它会从空场景开始。

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 01_project/rebuild.py -- ../sandbox/01_project/NewTake.blend
```

hamster、rig 负责造型和绑定。keyham、keybug 负责表演。mama、beet、grade 和 stepdist 共同决定坡度、站位与步幅。view 负责摄影。改推行距离后建议在工程副本上运行 tools/contact.py，脚本在副本的 08_preview 写出接触结果。

