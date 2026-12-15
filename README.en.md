# FaceRestore Batch

[简体中文](README.md) · English

## About

Detect and restore faces across image batches with separate model loaders and optional compilation for repeated inference.

**Features**

- Load face detectors and restoration models independently
- Filter detected faces by confidence across image batches
- Compile the detector and restorer separately

<a name="catalog"></a>

[Browse all 5 nodes and wiring diagrams](docs-en/nodes.md)

## Examples

<details>
<summary>Restore faces across an image batch</summary>

Nodes · [Face Detector Loader](docs-en/ports-01.md#node-4) · [FaceRestorerLoader](docs-en/ports-01.md#node-5) · [Face Restorer](docs-en/ports-01.md#node-1)

![Restore faces across an image batch (Chinese diagram)](docs-cn/art/workflow.svg)

![Face Detector Loader wiring diagram](docs-cn/art/node-004.svg)

</details>

## ComfyUI workflow

Start with [Face Detector Loader](docs-en/ports-01.md#node-4).

1. Load the face detector.
2. Connect the restoration model.
3. Pass in the image batch.
4. Inspect each restored image.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-facerestore-batch-offline@1.0.5 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `Face Restorer`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
