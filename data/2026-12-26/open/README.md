# 可直接下载的数据

[归档索引](../README.md) · [原包目录](../catalog/packages.csv) · [逐文件核验表](../catalog/members.csv)

这些文件来自前期工作包和六轮搜寻。下载后先核对数据单位，再确定能否用于路线计算。各来源保留独立的署名和使用条件。下列编号与原包目录对应。

| 数据 | 数量与使用说明 | 原包 |
|---|---|---|
| [香港行人网络](hong-kong/) · [公园匹配表及候选入口](hong-kong/park-candidates.zip) | 465,892 条二维网络记录。保留入口、轮椅障碍和坡度等原有字段。入口标记仅描述连接点 | E05 |
| [台北公园出入口](taipei-park-gates.csv) | 745 条入口记录，251 个不同的公园名称。保留投影坐标、宽度和坡度原值 | E06 |
| [大不列颠公园及花园](gb-park-access.zip) | 22,176 个场地，109,761 条出入口记录。其中 109,646 条可作行人入口候选 | E02 |
| [Project Sidewalk 聚合点](project-sidewalk-37.zip) · [逐站清单](project-sidewalk-37.csv) | 37 个公开站点、209,943 个聚合点。保留人工和机器标注计数，不能将未标注路段视为畅通 | R06 |
| [首尔测量表](seoul/summary_attributes.csv) · [测量规程](seoul/ground_truth_protocol.zip) · [原图来源与摘要](seoul/sources.csv) | 514 条属性，513 组经纬度。包括宽度、纵坡、横坡和路面状况。按不含扩展名的文件名匹配原图 | R04、R08–R16 |
| [弗吉尼亚北部坡口数据](NoVA_ADA_Curb_Ramp_Compliance.zip) | 70,159 个坡口调查点，附几何、属性、覆盖范围说明和派生指标。请区分州管设施覆盖范围与全市覆盖范围 | R04 |
| [葡萄牙波尔图标注](porto-labels.zip) | 2,044 个标注文件，保留类别定义和原说明。配套图像见发布方链接 | R04 |
| [加拿大奥沙瓦模型标签节选](oshawa-model-labels.csv) | 16 个模型标签，仅供核查线索。坐标是拍摄位置，不能作障碍物实测坐标 | R04 |

## 取用与署名

**香港**　原始数据来自香港特别行政区政府空间数据共享平台（CSDI Portal）。香港特别行政区政府及相关机构保留原数据知识产权。[地政总署行人网络](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-pedestrian-network) · [康乐及文化事务署场地数据](https://data.gov.hk/en-data/dataset/hk-lcsd-csdi-parks-zoos-gardens/resource/4eeaeac4-c93a-4168-99c1-2df99acf17eb) · [使用条款](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC)。

按原文件顺序下载 [01](hong-kong/network-01.zip)、[02](hong-kong/network-02.zip)、[03](hong-kong/network-03.zip)、[04](hong-kong/network-04.zip)、[05](hong-kong/network-05.zip)、[06](hong-kong/network-06.zip)。每份均为独立的 GeoJSON 要素集，解压后在 GIS 中合并图层。原始三维数据在前期整理时已转成二维几何。核验脚本将按序拼回原 E05 中的二维文件并比对哈希。[分包顺序与校验值](hong-kong/index.csv)。

**台北**　臺北市政府工務局公園路燈工程管理處，[臺北市公園無障礙出入口點位](https://data.gov.tw/dataset/152266)，[政府資料開放授權條款第 1 版](https://data.gov.tw/license)。原文件从 CP950 转为 UTF-8，保留原列名、文本和数值。坐标为原表 TW97 栏，使用前需确认坐标参考系。

**大不列颠**　Ordnance Survey，[OS Open Greenspace](https://www.ordnancesurvey.co.uk/products/os-open-greenspace)，[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。Contains OS data © Crown Copyright and database rights 2026. 本项目提取 Public Park Or Garden 场地及入口，坐标为 EPSG:27700，单位为米。行人候选入口包括 98,706 条 Pedestrian 和 10,940 条 Motor Vehicle And Pedestrian，排除 115 条仅机动车记录。入口类型不能证明轮椅能通过。

**Project Sidewalk**　Saha 等，2019，[Project Sidewalk](https://projectsidewalk.org/)。各站快照记录的许可为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。原始出处、时间和建议引用见各站的 metadata.json 以及[站点核验表](../notes/PS_核验与来源.csv)。经纬度拆列，去掉用户和单条标注的标识。只提取站点文件，原包中的巴约讷补充图层另见下载记录。包内 inventory.csv 还包括未取得记录的站点。

**首尔**　Lieu、Morra、Cadoni、Song、Mazzarello 和 Ratti，2026，[Seoul Sidewalk Accessibility Image Dataset](https://doi.org/10.5281/zenodo.22699523)，源记录标记为 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。保留原测量表和规程，使用时请同时引用配套研究。三份图像源 ZIP 由 Zenodo 提供，按[照片清单](../notes/Seoul_影像清单.csv)映射为项目的九个分包。

**弗吉尼亚北部**　Keystone GIS，2026，[NoVA ADA Curb Ramp Compliance Atlas (Day 89)](https://doi.org/10.5281/zenodo.22172395)，源记录标记为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。保留未改动的压缩包。请同时保留包内 README.txt 的来源与署名，包括 VDOT、US Census Bureau、USDOT/BTS 和 [© OpenStreetMap contributors，ODbL](https://www.openstreetmap.org/copyright)。

**波尔图**　Moreira 等，[Porto Accessibility Dataset (PTD)](https://doi.org/10.5281/zenodo.25534791)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。从原包提取标注、类别、配置和说明，保留 LICENSE 与原作者署名。复用时另见[配套论文](https://doi.org/10.1049/smc2.70020)。

**奥沙瓦**　Mir Kahol，2026，[AERA sidewalk accessibility survey, Oshawa, October 2026](https://doi.org/10.5281/zenodo.24642600)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。从 labels.geojson 提取类型、严重度、坐标、时间、置信度和定位精度，省略会话标识、影像和自由文本。
