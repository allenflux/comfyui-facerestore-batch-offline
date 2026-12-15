# FaceRestore Batch · 节点索引

[返回项目首页](../README.md) · [English](../docs-en/nodes.md)

按 ComfyUI 菜单分组。点击节点名查看接线图、参数和输出。导入 API 工作流时请使用 `class_type` 列中的标识。

接线图用实线表示必填输入和输出，虚线表示可选输入。每组最多画出四个端口，完整顺序见图下方的表格。

<a name="group-1"></a>

### FaceRestore

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Face Restorer](ports-01.md#node-1) | `FaceRestorerNode` | 4 / 0 | `IMAGE` |

<a name="group-2"></a>

### FaceRestore/Compilers

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Face Detector Compiler](ports-01.md#node-2) | `FaceDetectorCompiler` | 3 / 0 | 执行终点 |
| [Face Restore Model Compiler](ports-01.md#node-3) | `FaceRestoreModelCompiler` | 3 / 0 | 执行终点 |

<a name="group-3"></a>

### FaceRestore/Loaders

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Face Detector Loader](ports-01.md#node-4) | `FaceDetectorLoader` | 3 / 0 | `FACE_DETECTOR` |
| [FaceRestorerLoader](ports-01.md#node-5) | `FaceRestorerLoader` | 3 / 0 | `FACE_RESTORER` |
