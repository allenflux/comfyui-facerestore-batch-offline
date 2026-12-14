# FaceRestore Batch · 接线图册

[返回节点索引](../README.md#catalog)

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Face Restorer](#node-1) | `FaceRestorerNode` | 4 / 0 | `IMAGE` |
| [Face Detector Compiler](#node-2) | `FaceDetectorCompiler` | 3 / 0 | 执行终点 |
| [Face Restore Model Compiler](#node-3) | `FaceRestoreModelCompiler` | 3 / 0 | 执行终点 |
| [Face Detector Loader](#node-4) | `FaceDetectorLoader` | 3 / 0 | `FACE_DETECTOR` |
| [FaceRestorerLoader](#node-5) | `FaceRestorerLoader` | 3 / 0 | `FACE_RESTORER` |

<a name="node-1"></a>

### Face Restorer

工作流标识 `FaceRestorerNode`　·　菜单 `FaceRestore`

![Face Restorer · 接线图](art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `image` | `IMAGE` | 图像批次 |
| 必填 | `face_detector` | `FACE_DETECTOR` | — |
| 必填 | `face_restorer` | `FACE_RESTORER` | — |
| 必填 | `confidence` | `FLOAT` | 浮点数 |
| 输出 1 | `IMAGE` | `IMAGE` | 图像批次 |

<a name="node-2"></a>

### Face Detector Compiler

工作流标识 `FaceDetectorCompiler`　·　菜单 `FaceRestore/Compilers`

![Face Detector Compiler · 接线图](art/node-002.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `detector_model` | `COMBO` | 下拉选项 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `profile` | `COMBO` | 下拉选项 |

可作为工作流执行终点。

<a name="node-3"></a>

### Face Restore Model Compiler

工作流标识 `FaceRestoreModelCompiler`　·　菜单 `FaceRestore/Compilers`

![Face Restore Model Compiler · 接线图](art/node-003.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `model_file` | `COMBO` | 下拉选项 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `profile` | `COMBO` | 下拉选项 |

可作为工作流执行终点。

<a name="node-4"></a>

### Face Detector Loader

工作流标识 `FaceDetectorLoader`　·　菜单 `FaceRestore/Loaders`

![Face Detector Loader · 接线图](art/node-004.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `detector_model` | `COMBO` | 下拉选项 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `profile` | `COMBO` | 下拉选项 |
| 输出 1 | `FACE_DETECTOR` | `FACE_DETECTOR` | — |

<a name="node-5"></a>

### FaceRestorerLoader

工作流标识 `FaceRestorerLoader`　·　菜单 `FaceRestore/Loaders`

![FaceRestorerLoader · 接线图](art/node-005.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `model_file` | `COMBO` | 下拉选项 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `profile` | `COMBO` | 下拉选项 |
| 输出 1 | `FACE_RESTORER` | `FACE_RESTORER` | — |

[返回节点索引](../README.md#catalog)
