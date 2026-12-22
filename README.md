# 如皋中学数字校园 · SketchUp 建模源码

**V06 · 2026-12-22**　[版本记录](CHANGELOG.md) · [79 个场景](docs/V06/场景清单_V06.txt) · [贴图索引](docs/V06/贴图索引.md) · [组件回读](docs/V06/总模组件回读.csv)

用 Python 生成江苏省如皋中学的 SketchUp 总模和六个独立分区。本次发布采用《域见》V06 的建模代码，沿用 V05 的建筑比例和细部，元秀阁与嘉禾书院的门窗为关闭状态。打开总模，选择 **09、70、79** 查看两处建筑，选择 **76–78** 查看东看台的三段立体标语。图书馆的 11–13 号场景对应短片中的“曼芬咖啡吧”，14 号场景对应“书阶”。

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
| bar.skp | 曼芬咖啡吧与书阶 |
| south.skp | 主入口、校河及南区 |
| north.skp | 北街、食堂和宿舍区 |
| field.skp | 体育场及东看台 |

**再次生成会覆盖同名文件。** 在 SketchUp 中手工调整后请另存。分区与总模独立导出，手工改动不会自动同步到代码。仓库只收录生成模型所用的源码、题字轮廓、贴图采样区与文档。原始影像、SKP、短片和配乐另行保存。

## 修改位置

| 文件 | 用途 |
| --- | --- |
| `model/build.py`、`base.py`、`su.py` | 分区装配、几何图元、材质和 SketchUp 文件输出 |
| `westgate.py`、`inscription.json` | 西门、门房、校名铜字和桥面 |
| `facades.py`、`fences.py`、`tribune.py` | 沿街立面、围墙、看台 |
| `refit.py`、`yuan.py` | 老校门、双园叠石、书院与阁楼、阅览区、球场及食堂入口 |
| `fronts.py`、`signs.json` | 东看台下沿、实体字与字形轮廓 |
| `school.py`、`garden.py`、`land.py`、`cafe.py` | 主楼、庭院、园林和室内 |
| `site.py`、`kit.py`、`south.py`、`north.py`、`life.py`、`sports.py`、`details.py` | 河道、建筑组团、运动区和公共构件 |
| `views.py`、`newviews.py` | 相机及坐标换算。首批场景还分布在分区脚本中 |

平面比例沿用航拍判读，以露天篮球场长边约 28 米为参考。`views.py` 中的 `XY=1.05` 用于室外平面换算。模型尺寸未经现场实测。改比例时应同步核对空间接口、相机和测量表。若改变采样范围，需从本地影像重新准备相应贴图，仓库贴图的灰色留白没有原图信息。

## 复核和预览

生成全套模型后执行下列命令。最后两项需 NumPy，本版使用 2.4.3。核查表输出至 `model/`，现场记录请另存。

```powershell
python -X utf8 model/inspect_su.py
python -X utf8 model/check06.py
python -X utf8 model/walk.py
python -X utf8 model/survey.py
```

依次检查七个 SKP、79 个相机和总模内的组件变换、抽查三条通行路线、生成航拍控制点与广场比例表。改动楼梯、场景或组件层级时，同步调整对应的核查条件。可选用 Blender 4.2 渲染，仅读取自己生成的 `geo.bin`。

```powershell
blender -b -P model/render.py -- 1536 47 51 53 59 60
```

仓库已提供生成看台标语所需的 `signs.json`。如需重新生成字形，请在 `model` 目录下使用 PowerShell 运行 `./letters.ps1`。这一步另需微软雅黑、NumPy 和 mapbox-earcut，脚本会重写字形文件。

## 版本迭代

1. Gitee 的默认分支为 `master`，GitHub 的默认分支为 `main`。从最新发布版开始修改，保留旧场景编号。
2. 重建受影响的模型，核对结果记入 `CHANGELOG.md`，版本资料放在 `docs/<版本号>/`。
3. 发布时同步更新 `VERSION`、本页和 `model/su.py` 的版本信息。提交摘要采用 `YYYY-MM-DD VNN 变更摘要`，为同一提交创建注释标签并同步到两端。
4. 运行 `git show V06` 查看本次发布，`git show V03` 查看首次发布。
