# FaceRestore Batch

简体中文 · [English](README.en.md)

## 简介

对一批图片逐张检测人脸，修复后按原位置合成回去。

**主要功能**

- 分别加载人脸检测器和修复模型
- 按置信度筛选批量图片中的人脸
- 为检测器与修复模型分别提供编译节点

<a name="catalog"></a>

[查看全部 5 个节点及接线图](docs-cn/nodes.md)

## 示例

<details>
<summary>批量修复图像中的人脸</summary>

相关节点　[Face Detector Loader](docs-cn/ports-01.md#node-4) · [FaceRestorerLoader](docs-cn/ports-01.md#node-5) · [Face Restorer](docs-cn/ports-01.md#node-1)

![批量修复图像中的人脸](docs-cn/art/workflow.svg)

![Face Detector Loader 接线图](docs-cn/art/node-004.svg)

</details>

## ComfyUI 工作流

在画布上添加 [Face Detector Loader](docs-cn/ports-01.md#node-4)。

分别载入人脸检测器和修复模型，再接入同一批图像。处理连续帧时，可以对比修复前后的局部细节，检查相邻帧之间是否出现变化。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-facerestore-batch-offline@1.0.5 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `Face Restorer`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

---

[打包说明](PACKAGING.md)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-facerestore-batch-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-facerestore-batch`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`3` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
