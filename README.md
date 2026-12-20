# 如皋中学数字校园 · SketchUp 建模源码

**V03 · 2026-12-20**　[版本记录](CHANGELOG.md) · [69 个场景](docs/V03/场景清单_V03.txt) · [广场比例校核](docs/V03/广场比例校核.csv) · [贴图索引](docs/V03/贴图索引.md)

从模型参数生成校园总模和六个可独立编辑的 SketchUp 分区。V03 重点复核西主入口、北侧沿街、围墙与东看台。打开总模可依次切换场景 **47、51、53、59** 查看这四处。

## 生成模型

在 Windows 上使用 64 位 Python 3.12 和 SketchUp 2022。命令均从仓库根目录运行。仅生成几何数据时只需 Python 标准库。

```powershell
python -X utf8 model/build.py geo
python -X utf8 model/build.py all
```

第一条生成 `model/geo.bin`。第二条会重新生成几何，并加载 `C:/Program Files/SketchUp/SketchUp 2022/SketchUpAPI.dll` 写出下列文件。安装在其他目录时，将环境变量 `SU_HOME` 设为该 DLL 所在文件夹。仓库不包含 SketchUp 安装文件。

| model 下的文件 | 内容 |
| --- | --- |
| rugo.skp | 校园总模 |
| class.skp | 求是楼、东西庭院、大踏步与穿堂 |
| park.skp | 东西两园和西侧围墙 |
| bar.skp | 图书馆咖啡吧与书阶 |
| south.skp | 主入口、校河及南区 |
| north.skp | 北街、食堂和宿舍区 |
| field.skp | 体育场及东看台 |

**再次生成会覆盖同名文件。** 在 SketchUp 中手工调整后请另存。分区与总模独立导出，手工改动不会自动同步到代码。仓库只收录生成模型所用的源码、题字轮廓、贴图采样区与文档。原始影像、SKP 和渲染图另行保存。

## 修改位置

| 文件 | 用途 |
| --- | --- |
| `model/build.py`、`base.py`、`su.py` | 分区装配、几何图元、材质和 SketchUp 文件输出 |
| `westgate.py`、`inscription.json` | 西门、门房、校名铜字和桥面 |
| `facades.py`、`fences.py`、`tribune.py` | 沿街立面、围墙、看台 |
| `school.py`、`garden.py`、`land.py`、`cafe.py` | 主楼、庭院、园林和室内 |
| `site.py`、`kit.py`、`south.py`、`north.py`、`life.py`、`sports.py`、`details.py` | 河道、建筑组团、运动区和公共构件 |
| `views.py`、`newviews.py` | 相机及坐标换算。首批场景还分布在分区脚本中 |

平面比例沿用航拍判读，以露天篮球场长边约 28 米为参考。`views.py` 中的 `XY=1.05` 用于室外平面换算。模型尺寸未经现场实测。改比例时应同步核对空间接口、相机和测量表。若改变采样范围，需从本地影像重新准备相应贴图，仓库贴图的灰色留白没有原图信息。

## 复核和预览

生成全套模型后执行下列命令。最后两项需 NumPy，V03 使用 2.4.3。核查表输出至 `model/`，现场记录请另存。

```powershell
python -X utf8 model/inspect_su.py
python -X utf8 model/check03.py
python -X utf8 model/walk.py
python -X utf8 model/survey.py
```

依次检查七个 SKP、V03 相机和实例、贯通三条抽检线、生成航拍控制点与广场比例表。改动楼梯、场景或组件层级时，同步调整对应的核查条件。可选用 Blender 4.2 渲染，仅读取自己生成的 `geo.bin`。

```powershell
blender -b -P model/render.py -- 1536 47 51 53 59 60
```

## 版本迭代

1. 从最新的 `master` 建工作分支，按分区修改代码，尽量保留旧场景编号。
2. 生成并复核受影响的模型，把本轮核对依据、未确认尺寸和检查结果记入 `CHANGELOG.md`。版本资料放在 `docs/<版本号>/`。
3. 发布时同步更新 `VERSION` 和本页版本日期。提交信息使用 `YYYY-MM-DD VNN 变更摘要`，给发布提交建立同名注释标签。保留历史标签。
4. 需要回看本版时可运行 `git show V03`，或在干净的工作目录执行 `git switch --detach V03`。
