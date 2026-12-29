# 制作来源和使用范围

本项目为独立建筑与光照研究，未由酒店或品牌方制作、授权或背书。参考图、建筑资料和标识保留各自权利。仓库只附重建所需的环境光和材质，不提供第三方图册与平面图原件。

## 场景范围

- 以东侧弧形栈桥末端的水屋作为起点。146 是模型内编号，不能作为实际客房分配依据。
- 海边用餐区为 [度假村示意图](https://www.landmark-fine-travel.de/wp-content/uploads/Westin-Maldives-Resort-Map.pdf)中的 9 号 Hawker。路线、餐食和天气为视觉重建，不用于导航或测绘。

## 哪些地方靠推算

| 依据 | 如何使用 | 仍有不确定性的地方 |
| --- | --- | --- |
| [2023 年 8 月报道](https://maldives-magazine.com/the-westin-maldives-miriandhoo-resort.htm)和[酒店介绍册第 6 页航拍](https://www.singaporeair-holidays.com/zh/wp-content/uploads/PDF/MLE/WESTIN/Presentation-The-Westin-Maldives-Miriandhoo-Resort.pdf) | 两侧水屋 14 和 15 栋，沙屋 41 栋。沿用前版航拍定位，0.789 米每像素和旋转 −19.3° 只适用于校准用的 1080 像素图 | 示意图不作测绘底图。航拍日期、潮位、植被和每户改造时间有差别。岸边的水深与礁线都按图估算 |
| [Marriott 房型](https://www.marriott.com/en-us/hotels/mlewi-the-westin-maldives-miriandhoo-resort/rooms/premium-accommodations/)和[房型示意图](https://malediven.reise/the-westin-maldives-miriandhoo-resort/wohnen) | Heavenly Overwater Villa with Pool 约 194 平方米，按整个平台 16 × 12.125 米处理，水面开口 8.35 × 1.64 米 | 计入露台是本模型的面积解释。以现场池位定左右手，与无特定房号的网页示例有区别 |
| [2019 年实景](https://thepointsguy.com/hotel/reviews/westin-maldives-miriandhoo-resort/)、2024 年初的[房内](https://www.marskoin.com/entry/2024/02/01/063000)、[平台](https://www.marskoin.com/entry/2024/01/31/063000)与[栈桥](https://www.marskoin.com/entry/2024/01/28/110000) | 床边灯具、木格、软装、藤椅、露台桌、扶手和桥面木作 | 不同房号的旅行笔记只用于构造和材质。桥的朝向继续服从全岛航拍 |
| [Peia 设计资料](https://www.peiaassociati.it/progetti/five-star-resort-in-maldives/)、[公共建筑](https://www.peiaassociati.it/progetti/the-westin-maldives-miriandhoo-resort-additional-buildings/?from=anno)、[官方餐饮介绍](https://www.marriott.com/en-us/hotels/mlewi-the-westin-maldives-miriandhoo-resort/dining/)与介绍册第 34–35 页 | Hawker 的柱距、挑檐与开放厨房，Spa、酒吧、码头和公共区外形 | 除两处目标室内外，仅做外观及透过开口可见的内容。其他房间共用若干建筑母件 |
| [2024 年 7 月的 Hawker 用餐照片](https://hungryhongkong.net/2024/07/hawker-at-the-westin-maldives-miriandhoo-resort.html) | 汤粉、牛肉沙嗲、竹签扁柄、黄瓜、饭块、蘸料、搪瓷杯盘和座椅的大致样式 | 所选餐品、杯中饮品、桌号、摆放、锅火时刻及光线为创作处理 |

## 构建输入

[地形和建筑生成程序](layout/make.py)沿用前期图面标定。[整岛模块](island/)和[两项精修](finishing/)生成建筑、构件和动画。首轮使用 [sky2.hdr](../references/sky2.hdr) 和 [23 个纹理及光照文件](../assets/island/)，包括 18 个地表和建材通道、5 张天空 HDRI，沿用 [Poly Haven 的 CC0 素材](https://polyhaven.com/license)。这些天空用于照明，不能证明当日天气。

新增的 [Wood Planks Grey](https://polyhaven.com/a/wood_planks_grey)、[Sand 03](https://polyhaven.com/a/sand_03)、[Coast Sand 03](https://polyhaven.com/a/coast_sand_03) 和 [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) 依 [Poly Haven CC0](https://polyhaven.com/en/license) 使用。[文件来源与哈希](../assets/textures/polyhaven.json)列出本次使用的通道。晴天、雨幕、细浪与投向水下的光在本机计算。岸边的[脚印、细屑和压痕](../assets/textures/sand-step.png)由[参数生成](sand_marks.py)，没有使用个人脚印或位置记录。湿度沿模型的地势估计，未使用当地当日潮位资料。

[输入校验表](inputs.sha256)记录当前构建文件的字节摘要。场景中的照明、海况和动作包含创作处理，不能用来推断当日风速、潮位、天气或拍摄时钟。
