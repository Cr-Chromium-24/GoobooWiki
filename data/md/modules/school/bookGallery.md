| 名称  | scalesWithGL | minGL | maxGL | effect |
| --- | ------------ | ----- | ----- | ------ |
| redGain | true | 20 | 119 | 红色油漆增益*｛$lvl  \cdot  0.02 + 1$｝ |
| converterCap | true | 40 | 139 | 转换器容量+｛$lvl  \cdot  20$｝ |
| shapeGain | true | 60 |  | 形状增益*｛${(1.01)}^{lvl}$｝ |
| packageCap | true | 80 | 178 | 包裹容量+｛$\text{向上取整}(lvl / 2)$｝ |
| drumCap | true | 100 | 190 | 所有鼓上限+｛$\text{向上取整}(lvl / 10)$｝ |
| canvasSpeed | true | 120 | 219 | 画布速度*｛$lvl  \cdot  0.01 + 1$｝ |
