# FaceRestore Batch · Node index

[Back to README](../README.en.md) · [简体中文](../docs-cn/nodes.md)

Nodes are grouped by ComfyUI menu. Select a node for its wiring diagram, parameters and outputs. Use the exact `class_type` in API workflows.

Solid lines indicate required inputs and outputs. Dashed lines indicate optional inputs. Diagrams show up to four ports per group. The tables list every port in order.

<a name="group-1"></a>

### FaceRestore

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Face Restorer](ports-01.md#node-1) | `FaceRestorerNode` | 4 / 0 | `IMAGE` |

<a name="group-2"></a>

### FaceRestore/Compilers

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Face Detector Compiler](ports-01.md#node-2) | `FaceDetectorCompiler` | 3 / 0 | Output node |
| [Face Restore Model Compiler](ports-01.md#node-3) | `FaceRestoreModelCompiler` | 3 / 0 | Output node |

<a name="group-3"></a>

### FaceRestore/Loaders

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Face Detector Loader](ports-01.md#node-4) | `FaceDetectorLoader` | 3 / 0 | `FACE_DETECTOR` |
| [FaceRestorerLoader](ports-01.md#node-5) | `FaceRestorerLoader` | 3 / 0 | `FACE_RESTORER` |
