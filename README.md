# 余温　EMBER

**折叠椅商业广告　·　单镜头 S01　·　10 秒　·　1920 × 1080　·　60 fps**

[下载成片 · 1080p60](https://raw.githubusercontent.com/jierqiu1204-star/ember-chair/main/07_output/Ember_1080p60.mp4)　[下载小样 · 720p60](https://raw.githubusercontent.com/jierqiu1204-star/ember-chair/main/08_preview/S01/S01_Ember_720p60.mp4)　[首中尾对照](08_preview/S01/Master_check.jpg)　[单灯测试](08_preview/S01/Light_pass.jpg)　[交付与授权附件](02_assets/Contract_Annex.pdf)

相机从左前方降到交叉管架，靠近黄铜转轴。转到背面时，逆光勾出包边和帆布的织纹。窄光掠过木扶手和椅面，相机绕满一周，退回整椅。片中没有字卡或旁白。

![从整椅到转轴、靠背、扶手，再回到整椅的八个画面](08_preview/Ember.jpg)

## 看光线如何移动

| 帧号 | 片内位置 | 复看重点 |
| --- | --- | --- |
| 1 和 600 | 首尾 | 椅脚接地、折叠支架、收尾构图 |
| 104 | 1.72 秒 | 管架反光与座布弧度 |
| 169 | 2.80 秒 | 黄铜轴盖的刻纹、镶边和窄光 |
| 264 | 4.38 秒 | 管架边缘的反光和靠背轮廓 |
| 300 | 4.98 秒 | 背部帆布、针脚、包边和皮标 |
| 416 | 6.92 秒 | 木扶手的纹路与连接处 |
| 483 | 8.03 秒 | 座面和包边在侧光下的起伏 |

第 1 帧从 0 秒开始。帧号与 60 fps 时间码见[回看表](08_preview/Cue_sheet.csv)。[单灯测试图](08_preview/S01/Light_pass.jpg)每行固定同一机位，只改变一盏灯的位置、方向及亮度。横向比较能看清高光移动。测试图单独渲染，未剪入成片。

## 打开工程

请完整下载并保持八个目录的相对位置。图序约 4.5 GB，全仓库使用普通 Git 文件。用 Git 下载时建议预留至少 10 GB 空间。将下面显示的提交号与站内交付记录比对。

```sh
git clone --depth 1 https://github.com/jierqiu1204-star/ember-chair.git
cd ember-chair
git rev-parse HEAD
```

用 **Blender 5.3.1** 打开下列文件。主工程、控制版和逐帧版分别对应同一镜头的三种编辑方式，任选一个即可。剪辑工程按原顺序使用 600 张图和两条分轨。

| 要做的事 | 文件 | 操作 |
| --- | --- | --- |
| 改外观或摄影 | [01_project/Ember.blend](01_project/Ember.blend) | 集合 01 至 05 收纳椅体、转轴、织物、装饰与木件。06 为摄影棚，07 为灯光和遮光板，08 为相机。可编辑物体、节点材质、运镜、焦距、景深和灯光。 |
| 用骨骼调整造型与运镜 | [01_project/Ember_Controls.blend](01_project/Ember_Controls.blend) | 选择集合 09 的骨架，进入姿态模式。`Chair` 移动整椅，`Medallion.L` 和 `Medallion.R` 可绕各自局部 Y 轴转动轴盖。`Camera`、`Brush`、`Sweep` 和 `Amber` 有位移及旋转关键帧。 |
| 按帧取用动画 | [03_cache/Ember_Baked.blend](03_cache/Ember_Baked.blend) | 相机与灯光动画按帧烘焙，详见[采样参数](03_cache/Bake_settings.json)。折叠椅全程展开，座布使用预设弧面。控制骨用于摆位和拍摄，未设置收折动作。本片无角色或动力学模拟，无需另取仿真缓存。 |
| 剪辑或重新混音 | [05_edit/Ember_Edit.blend](05_edit/Ember_Edit.blend) | 在视频序列编辑器中修改图序和两条音轨。通道 1 为器乐，2 为拟音，3 为画面。`06_audio/03_Master.wav` 是两轨的合并母带，使用时请先静音分轨。 |

### 渲染与声音

- 主工程以米为单位。第 1 至 600 帧含首尾，Cycles 自适应采样上限 24，阈值 0.034，AgX 高对比度，运动模糊快门 0.36 帧。模型与程序材质都在工程内，无需外接贴图、链接库、字体或第三方插件。
- [正式图序](04_render/S01)采用 16 位 RGB PNG。主工程与逐帧版保存的输出路径是 `//../04_render/S01/Ember_`。控制版另存到 `//../04_render/Control_Check/Check_`，避免覆盖正片。**重新渲染前先把输出改到新目录**，以免覆盖交付帧。制作时使用 Metal，其他电脑可用 CPU。不同设备的降噪结果可能有细微差异。
- 剪辑工程使用 Standard 和 sRGB，直接读取已经完成显示变换的图序。三份 WAV 均为 48 kHz、立体声、16 位 PCM。成片使用 H.264 和 AAC，最后编码使用 FFmpeg 7.1.1。[拟音位置](02_assets/Audio_cues.csv)按 48 kHz 采样点记录。

## 可重复的检查

在仓库根目录运行以下命令。前两项只读文件。Python 检查仅用标准库，建议使用 Python 3.9 或更高版本。Blender 命令使用自带的 Python 环境。若终端找不到 `blender`，用 Blender 5.3.1 可执行文件的完整路径替换该命令名。

```sh
python3 08_preview/checks/verify.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/reopen.py -- 5682
```

- 第一项按[文件表](02_assets/File_schedule.csv)核验字节数和 SHA-256，并核对作品索引、600 张图、三份声音文件和成片清单。文件表不列自身，交付记录另附其 SHA-256。
- 第二项打开四份工程，比较 600 帧的物体变换、镜头参数、光源能量和控制骨，检查图序与音轨的相对路径。见[实测输出](08_preview/checks/Verification.txt)、[控制版测试](08_preview/checks/Controls.json)和[特写复渲](08_preview/checks/Still_tests.json)。
- [首中尾联系表](08_preview/S01/Contact.jpg)可整体回看。[同帧对照](08_preview/S01/Master_check.jpg)比较成片、图序和 CPU 独立复渲图。[主工程与逐帧版核对图](08_preview/S01/Comparison.jpg)及同目录下的三张 `Recheck` 原图可放大检查。
- 如需复现本次编码，先安装含 libx264 和 AAC 的 FFmpeg。以下命令读取交付图序与合并母带，在仓库外写入一个新文件。它不会读取此后对剪辑工程所做的调整，也不会覆盖已有文件。见[重导出记录](08_preview/checks/Export.json)。

```sh
python3 05_edit/export_master.py ../Ember_rebuilt.mp4
```

## 交付与授权

[工程与授权清单](manifest.json)　[分镜表](shotlist.csv)　[候选清单](02_assets/Candidate.csv)　[创作及权属链](02_assets/Rights.md)　[素材与许可依据](02_assets/BOM.csv)　[声音来源](02_assets/Audio_sources.csv)　[作品文件索引](02_assets/Work_index.csv)

使用 OpenAI Codex 辅助制作和复验，器乐与非语言拟音由 OpenAI Sound 分别生成。参考视频仅用于研究摄影与光线。交付范围、验收使用及赏金支付后的权利归属见[合同附件](02_assets/Contract_Annex.pdf)和[权属说明](02_assets/Rights.md)。仓库供委托项目取回与核验，未另授公众开源许可。
