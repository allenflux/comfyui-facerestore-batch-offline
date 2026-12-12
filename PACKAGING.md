# Packaging & Hardening Summary — `comfyui-facerestore-batch-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-facerestore-batch-offline` |
| Version | `1.0.2` |
| PublisherId | `thirdparty` |
| Python Files Modified | `1` / `2` |
| OOM Preflight Call Sites Guarded | `3` |
| HuggingFace Calls Hardened (`local_files_only=True`) | `0` |
| Runtime `pip` Calls Neutralized | `0` |
| `torch.cuda.empty_cache()` Guarded | `0` |
| Public Sanitization | 公开化元数据脱敏 |
| Non-Runtime Bloat / Venv Files Stripped | `1` |
| Syntax Check (`compile` all `.py`) | **PASS** (`0` compiled) |
| Strict Public Safety Scan (text + binary) | **PASS** (0 internal domains/IPs/secrets) |

## 本轮复核（2026-12-12）

- 执行时校验离线模型文件，缺失时说明节点参数、模型目录和本地 ONNX Runtime 依赖。
- ZIP 候选版本为 `1.0.2`。此候选包尚缺目标镜像生成的节点清单。完整工作流、GPU 和 OOM 验收等待实测。
