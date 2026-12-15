# FaceRestore Batch · Node reference

[Node index](nodes.md)

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Face Restorer](#node-1) | `FaceRestorerNode` | 4 / 0 | `IMAGE` |
| [Face Detector Compiler](#node-2) | `FaceDetectorCompiler` | 3 / 0 | Output node |
| [Face Restore Model Compiler](#node-3) | `FaceRestoreModelCompiler` | 3 / 0 | Output node |
| [Face Detector Loader](#node-4) | `FaceDetectorLoader` | 3 / 0 | `FACE_DETECTOR` |
| [FaceRestorerLoader](#node-5) | `FaceRestorerLoader` | 3 / 0 | `FACE_RESTORER` |

<a name="node-1"></a>

### Face Restorer

Workflow ID `FaceRestorerNode` · Menu `FaceRestore`

![Face Restorer · wiring diagram](../docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `image` | `IMAGE` | Image batch |
| Required | `face_detector` | `FACE_DETECTOR` | — |
| Required | `face_restorer` | `FACE_RESTORER` | — |
| Required | `confidence` | `FLOAT` | Float |
| Output 1 | `IMAGE` | `IMAGE` | Image batch |

<a name="node-2"></a>

### Face Detector Compiler

Workflow ID `FaceDetectorCompiler` · Menu `FaceRestore/Compilers`

![Face Detector Compiler · wiring diagram](../docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `detector_model` | `COMBO` | Dropdown |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `profile` | `COMBO` | Dropdown |

This node can serve as a workflow output.

<a name="node-3"></a>

### Face Restore Model Compiler

Workflow ID `FaceRestoreModelCompiler` · Menu `FaceRestore/Compilers`

![Face Restore Model Compiler · wiring diagram](../docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `model_file` | `COMBO` | Dropdown |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `profile` | `COMBO` | Dropdown |

This node can serve as a workflow output.

<a name="node-4"></a>

### Face Detector Loader

Workflow ID `FaceDetectorLoader` · Menu `FaceRestore/Loaders`

![Face Detector Loader · wiring diagram](../docs-cn/art/node-004.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `detector_model` | `COMBO` | Dropdown |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `profile` | `COMBO` | Dropdown |
| Output 1 | `FACE_DETECTOR` | `FACE_DETECTOR` | — |

<a name="node-5"></a>

### FaceRestorerLoader

Workflow ID `FaceRestorerLoader` · Menu `FaceRestore/Loaders`

![FaceRestorerLoader · wiring diagram](../docs-cn/art/node-005.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `model_file` | `COMBO` | Dropdown |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `profile` | `COMBO` | Dropdown |
| Output 1 | `FACE_RESTORER` | `FACE_RESTORER` | — |

[Node index](nodes.md)
