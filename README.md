# Miriandhoo · December 2023

马尔代夫米兰胡岛的 Blender 三维场景。沿海上木栈桥从 146 号水屋走进椰林，再走到 Hawker 海边的两人桌。

**[下载 Blender 母版](https://github.com/yuanhaorannnnnn/miriandhoo-2023/releases/download/v5/Miriandhoo.blend)**　·　[六张原图](成品/)　·　[从空场景重建](source/README.md)　·　[验收记录](source/verification.json)

![椰树荫下](成品/04%20·%20椰树荫下.png)

## 打开场景

用 Blender 4.3.0 打开母版。Film、Walk、Stills 三个场景共用同一座岛。按 Shift + ← 回到预览起点，空格播放 10 秒。切换到 Walk 可以查看步行路线，Stills 提供独立机位。

## 获取完整版本

六张图、源码和构建素材随仓库下载。独立母版在同版本 Release 中。以下命令使用 Git、curl 和含 NumPy、Pillow 的 Python 3.11。

```bash
git clone --branch v5 https://github.com/yuanhaorannnnnn/miriandhoo-2023.git
cd miriandhoo-2023
curl -fL https://github.com/yuanhaorannnnnn/miriandhoo-2023/releases/download/v5/Miriandhoo.blend -o 成品/Miriandhoo.blend
python3 -B source/verify.py
```

要从源码重建，只需克隆仓库并按[构建说明](source/README.md)执行。构建不读取成品母版。

场景内容比对通过。复渲有少量像素超过 1 级的严格阈值，详见[逐图报告](source/README.md#公开版验收)。

## 许可与来源

独立制作的建筑可视化作品。房号为场景编号，空间尺寸与光照含估算，不能用作实地测绘或酒店服务信息。自有作品使用 [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)。第三方素材和标识保留各自权利，见[资料来源和还原范围](source/SOURCES.md)。
