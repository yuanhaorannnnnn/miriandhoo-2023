# 米兰胡岛 · 第五版生产归档

日常查看和编辑直接打开[成品母版](https://github.com/yuanhaorannnnnn/miriandhoo-2023/releases/download/v5/Miriandhoo.blend)。母版已打包，默认保留 10 秒时间轴预览。本目录用于改生成规则、重建、重拍和复验。另见[来源和推断范围](SOURCES.md)与[本次重建的核验结果](verification.json)。

## 交付边界

本仓库交付岛屿场景。查看、编辑与复渲只需 Blender 和已打包的母版。生成天空、海面、建筑和步行镜头的程序，以及检查场景与成片的脚本，随源码保留。步行路线是相机动画，未验证人物动力学。

后续发布时，若某段代码只用于通用查看器、仿真平台或运行时加载，请在对应软件仓库维护。这里记录兼容版本与用法。验收时分开检查母版能否脱离源码打开，以及源码能否脱离成品从空场景重建。

## 本机复建

在仓库根目录执行。先确保下方列出的系统工具和基础 Python 依赖已经就绪。只需代码和输入素材即可重建，无需下载母版。核验成品时先按[仓库首页](../README.md)取回母版。以下命令会新建独立目录，已有文件不会被覆盖。

```bash
# 使用带 NumPy 和 SciPy 的 Python 3.11 创建独立的 bpy 环境
envdir=$(mktemp -d)
python3.11 -m venv --symlinks "$envdir"
export BP="$envdir/bin/python"
# 构建沙箱用绝对软链接映射基础解释器
if [ -L "$BP" ]; then ln -sfn "$(readlink -f "$BP")" "$BP"; fi
"$BP" -m pip install bpy==4.3.0 numpy==1.26.4
scratch=$(mktemp -d)
out="$scratch/run"
source/rebuild.sh "$out"
printf '%s\n' "$out/Miriandhoo.blend"
```

- [rebuild.sh](rebuild.sh) 只读挂载 [源码与参数](./)、[岛上纹理](../assets/island/)、[其他材质](../assets/textures/) 和 [sky2.hdr](../references/sky2.hdr)。Bubblewrap 隔离网络、用户主目录、成品、回收站和旧缓存。入口检查构建区无工程和几何缓存，再核对 Blender 为空场景。
- 实测 Linux x86-64、Bash、Bubblewrap、flock、sha256sum、G++ 13.3 和 Python 3.11.7。BP 指向含 bpy 4.3.0、NumPy 1.26.4 的 venv，基础 Python 需要 NumPy 1.26.4 和 SciPy 1.15.3。脚本按本机解释器绝对软链接及标准库目录挂载。基础 Python 采用独立安装前缀和共享库目录，系统自带 Python 的目录布局可能不同。建议准备 10 GiB 可用磁盘空间。
- [输入校验表](inputs.sha256)锁定已验收版本。变更生成规则时，在制作副本中同步更新受影响的参数绑定和校验表。脚本或输入缺失时构建会停止。
- 输出目录顶层的 Miriandhoo.blend 可直接独立使用。work 里的中间场景、波场、餐盘和检查数据只用于本轮复验，无需另存历史工程。

## 构建顺序

1. [make.py](layout/make.py) 从空场景生成全岛布局。[restore.py](island/restore.py) 加入建筑、室内、植被、海面和动画，校验路线。[refit.py](finishing/refit.py) 和 [vessels.py](finishing/vessels.py) 调整床顶框架和早餐杯壁。阶段间只读本次生成的工程。
2. [build.sh](build.sh) 校验本次生成的岛体，计算 9 份波场，按 [48 个主步骤](calibration/passes.txt) 生成初拍场景 work/Initial.blend。
3. [build_final.sh](build_final.sh) 从初拍网格提取餐盘，编译 [overhang.cpp](overhang.cpp)，由 [satay_cut.py](satay_cut.py) 重新雕刻烤串并校验几何摘要。[revision.py](revision.py) 应用[餐盘支点参数](calibration/plate.json)、烤色、日出和潮痕。
4. [complete.py](complete.py) 保存预览范围、时间轴显示及内嵌说明。预览从第 16198 帧到 16437 帧，24 fps。完整 Film、Walk、Stills 均在母版中。

天空、细波与足迹直接使用归档输入。维护这些生成程序时，另在临时副本运行 fair.sh、rain.sh、spectrum.py 或 sand_marks.py。它们会写出素材。原天空参数分别为 8960 1728 4 .037 与 10496 2160 4 .016。可选的生成程序使用 C++17、OpenMP、OpenCV、SciPy、NumPy 与 Pillow。

## 重做验收

继续使用上面的 out 和 BP。比对阶段才读取成品。普通 python3 需 NumPy 和 Pillow。以下命令会分别生成新的检查记录、路线测量和六张复渲图。最后一条在输出目录生成 verification.json，不改项目内的报告。

```bash
source/inspect.sh "$out"
"$BP" -B -u source/walk.py "$out/Miriandhoo.blend" source/calibration/path.json "$out/clearance.json"
source/reprint.sh "$out"
python3 -B source/verify.py "$out"
```

| 成品 | 机位 | 帧 | 原摄影阶段 |
|---|---:|---:|---|
| 146 的早晨 | 149 | 436 | 初拍 |
| 水上的早餐 | 71 | 761 | 初拍 |
| 起风的时候 | 74 | 986 | 初拍 |
| 椰树荫下 | 265 | 1364 | 初拍 |
| Hawker 的两人桌 | 229 | 1668 | 定稿 |
| 入夜的水屋 | 207 | 2113 | 初拍 |

六张均用 Cycles，长边 3840，最多 168 次采样，噪声阈值 0.0105，种子 231223，OpenImageDenoise。本机复验用 RTX 4090 和 OptiX。第 2 张保留竖幅。复渲 PNG 带程序元数据，逐像素比较只读 RGB。其他设备及版本可能有额外差异。

按同一机位和摄影阶段复拍。五张初拍图取自本次重建的初拍阶段，餐桌取自重建后的最终母版。读取相机表、网格和动画、材质与灯光、已打包内容、时间轴和路径，检查代表性接触。重存压缩工程时文件摘要会变化。报告中的字段相同不代表遍历了 Blender 全部内部数据。路线检查用于画面连续性，未模拟真人运动。

## 公开版验收

两次从空场景构建，核对了 387 个网格、9,803 个对象变换、784 组动画、500 组着色节点、相机、灯光、场景设置及 47 张打包图像。所测内容一致，独立打开不需要外部文件。约 642 米步行路线上的 9,166 个采样位置未检出缺失支撑、身体穿入或过高台阶。

复渲差异按每通道 8 位 RGB 统计。像素只要有一个通道绝对差大于 1，就计入第三列。

| 图号 | 最大通道差 | 超过 1 级的像素数 | 平均绝对通道差 |
|---|---:|---:|---:|
| 1 | 1 | 0 | 0.022529 |
| 2 | 1 | 0 | 0.021394 |
| 3 | 1 | 0 | 0.027867 |
| 4 | 2 | 2 | 0.015133 |
| 5 | 1 | 0 | 0.021366 |
| 6 | 2 | 1 | 0.018498 |

严格像素检查有未通过项。无参数运行 verify.py 核验归档文件；传入新构建目录时，任一通道绝对差超过 1 级都会写出报告并返回非零状态。未验证其他操作系统、渲染设备或 Blender 版本。
