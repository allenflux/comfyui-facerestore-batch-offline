
# [comfyui-offline] 运行前内存预检与离线安全辅助加载
def _load_offline_mem_helper():
    import importlib.util as _iu, os as _os, sys as _sys
    _k = '_comfy_offline_mem_5f3d872bcd'
    _m = _sys.modules.get(_k)
    if _m is None:
        _p = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '.', '_offline_memory.py'))
        _sp = _iu.spec_from_file_location(_k, _p)
        _m = _iu.module_from_spec(_sp)
        _sys.modules[_k] = _m
        _sp.loader.exec_module(_m)
    return _m
_om = _load_offline_mem_helper()
import os
import torch
import numpy as np
from PIL import Image
import folder_paths
import cv2
from itertools import product
from math import ceil

# --- Utility Functions ---
def pil2tensor(image):
    return torch.from_numpy(np.array(image).astype(np.float32) / 255.0).unsqueeze(0)

def tensor2pil(tensor):
    return Image.fromarray(np.clip((255. * tensor.cpu().numpy().squeeze()), 0, 255).astype(np.uint8))

# --- Face Detection Model & Helpers (Full Implementation) ---
def conv_bn(inp, oup, stride=1, leaky=0):
    return torch.nn.Sequential(torch.nn.Conv2d(inp, oup, 3, stride, 1, bias=False), torch.nn.BatchNorm2d(oup), torch.nn.LeakyReLU(negative_slope=leaky, inplace=True))

class FPN(torch.nn.Module):
    def __init__(self, in_channels_list, out_channels):
        super(FPN, self).__init__()
        leaky = 0.1 if out_channels <= 64 else 0
        self.output1 = conv_bn(in_channels_list[0], out_channels, stride=1, leaky=leaky)
        self.output2 = conv_bn(in_channels_list[1], out_channels, stride=1, leaky=leaky)
        self.output3 = conv_bn(in_channels_list[2], out_channels, stride=1, leaky=leaky)
        self.merge1 = conv_bn(out_channels, out_channels, leaky=leaky)
        self.merge2 = conv_bn(out_channels, out_channels, leaky=leaky)

    def forward(self, input_list):
        output1, output2, output3 = self.output1(input_list[0]), self.output2(input_list[1]), self.output3(input_list[2])
        up3 = torch.nn.functional.interpolate(output3, size=[output2.size(2), output2.size(3)], mode="nearest")
        output2 = self.merge2(output2 + up3)
        up2 = torch.nn.functional.interpolate(output2, size=[output1.size(2), output1.size(3)], mode="nearest")
        output1 = self.merge1(output1 + up2)
        return [output1, output2, output3]

class SSH(torch.nn.Module):
    def __init__(self, in_channel, out_channel):
        super(SSH, self).__init__()
        leaky = 0.1 if out_channel <= 64 else 0
        self.conv3X3 = conv_bn(in_channel, out_channel // 2, stride=1, leaky=leaky)
        self.conv5X5_1 = conv_bn(in_channel, out_channel // 4, stride=1, leaky=leaky)
        self.conv5X5_2 = conv_bn(out_channel // 4, out_channel // 4, stride=1, leaky=leaky)
        self.conv7X7_2 = conv_bn(out_channel // 4, out_channel // 4, stride=1, leaky=leaky)
        self.conv7x7_3 = conv_bn(out_channel // 4, out_channel // 4, stride=1, leaky=leaky)

    def forward(self, input):
        return torch.nn.functional.relu(torch.cat([self.conv3X3(input), self.conv5X5_2(self.conv5X5_1(input)), self.conv7x7_3(self.conv7X7_2(self.conv5X5_1(input)))], dim=1))

class RetinaFace(torch.nn.Module):
    def __init__(self, cfg):
        super(RetinaFace, self).__init__()
        from torchvision.models import mobilenet_v2
        self.body = torch.nn.Sequential(*mobilenet_v2(weights=None).features)
        in_channels_list = [self.body[3].conv[0][0].in_channels, self.body[6].conv[0][0].in_channels, self.body[13].conv[0][0].in_channels]
        self.fpn = FPN(in_channels_list, cfg['out_channel'])
        self.ssh1, self.ssh2, self.ssh3 = SSH(cfg['out_channel'], cfg['out_channel']), SSH(cfg['out_channel'], cfg['out_channel']), SSH(cfg['out_channel'], cfg['out_channel'])
        self.ClassHead, self.BboxHead, self.LandmarkHead = [torch.nn.ModuleList([torch.nn.Conv2d(cfg['out_channel'], an*n, kernel_size=1) for _ in range(3)]) for an, n in [(2,2), (2,4), (2,10)]]

    def forward(self, inputs):
        base_feats = [self.body[3](self.body[2](self.body[1](self.body[0](inputs)))), self.body[6](self.body[5](self.body[4](base_feats[0]))), self.body[13](self.body[12](self.body[11](self.body[10](self.body[9](self.body[8](self.body[7](base_feats[1])))))))]
        fpn_features = self.fpn(base_feats)
        features = [self.ssh1(fpn_features[0]), self.ssh2(fpn_features[1]), self.ssh3(fpn_features[2])]
        classifications = torch.cat([self.ClassHead[i](feature).permute(0, 2, 3, 1).contiguous().view(inputs.shape[0], -1, 2) for i, feature in enumerate(features)], dim=1)
        bbox_regressions = torch.cat([self.BboxHead[i](feature).permute(0, 2, 3, 1).contiguous().view(inputs.shape[0], -1, 4) for i, feature in enumerate(features)], dim=1)
        ldm_regressions = torch.cat([self.LandmarkHead[i](feature).permute(0, 2, 3, 1).contiguous().view(inputs.shape[0], -1, 10) for i, feature in enumerate(features)], dim=1)
        return bbox_regressions, torch.nn.functional.softmax(classifications, dim=-1), ldm_regressions

class PriorBox:
    def __init__(self, cfg, image_size=None):
        self.min_sizes, self.steps, self.clip = cfg['min_sizes'], cfg['steps'], cfg['clip']
        self.image_size, self.feature_maps = image_size, [[ceil(image_size[0]/step), ceil(image_size[1]/step)] for step in cfg['steps']]
    def forward(self):
        return torch.Tensor([[cxcy for k, f in enumerate(self.feature_maps) for i, j in product(range(f[0]), range(f[1])) for min_size in self.min_sizes[k] for cxcy in [(j + 0.5) * self.steps[k] / self.image_size[1], (i + 0.5) * self.steps[k] / self.image_size[0], min_size / self.image_size[1], min_size / self.image_size[0]]][i] for i in range(4)]).view(-1, 4)

def decode(loc, priors, variances): return torch.cat((priors[:, :2] + loc[:, :2] * variances[0] * priors[:, 2:], priors[:, 2:] * torch.exp(loc[:, 2:] * variances[1])), 1)
def decode_landm(pre, priors, variances): return torch.cat(tuple(priors[:, :2] + pre[:, 2*i:2*i+2] * variances[0] * priors[:, 2:] for i in range(5)), 1)
def py_cpu_nms(dets, thresh):
    x1, y1, x2, y2, scores = dets[:, 0], dets[:, 1], dets[:, 2], dets[:, 3], dets[:, 4]
    areas, order = (x2 - x1 + 1) * (y2 - y1 + 1), scores.argsort()[::-1].copy()
    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(i)
        xx1, yy1, xx2, yy2 = np.maximum(x1[i], x1[order[1:]]), np.maximum(y1[i], y1[order[1:]]), np.minimum(x2[i], x2[order[1:]]), np.minimum(y2[i], y2[order[1:]])
        w, h = np.maximum(0.0, xx2 - xx1 + 1), np.maximum(0.0, yy2 - yy1 + 1)
        ovr = (w * h) / (areas[i] + areas[order[1:]] - (w * h))
        order = order[np.where(ovr <= thresh)[0] + 1]
    return keep

# --- Node Definitions ---

def get_model_list(folder_name, exts):
    try:
        dir_path = folder_paths.get_folder_paths(folder_name)[0]
        return [f for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f)) and f.split('.')[-1].lower() in exts]
    except:
        return []

def create_provider_options(model_path, fp16, profile):
    return {
        "trt_fp16_enable": fp16,
        "trt_engine_cache_enable": True,
        "trt_engine_cache_path": os.path.dirname(model_path),
        "trt_engine_cache_prefix": f"{os.path.basename(model_path)}_{profile}_{'fp16' if fp16 else 'fp32'}",
    }

def resolve_local_model(folder, model_name, parameter, example):
    try:
        model_path = folder_paths.get_full_path(folder, model_name) if model_name else None
    except KeyError:
        model_path = None
    if not model_path or not os.path.isfile(model_path):
        suggested = os.path.join(folder_paths.models_dir, folder, example)
        raise FileNotFoundError(
            f"FaceRestore Batch 找不到参数 `{parameter}` 选择的本地模型 {model_name!r}。"
            f"请把模型放在 ComfyUI 的模型目录，例如 `{suggested}`，刷新节点后重新选择。"
        )
    return model_path

def open_session(model_path, providers):
    try:
        import onnxruntime
    except ImportError as exc:
        raise RuntimeError(
            "FaceRestore Batch 需要支持 CUDA/TensorRT 的 ONNX Runtime。"
            "请在 ComfyUI 的 Python 环境中用已准备的本地 wheel 安装 onnxruntime-gpu，"
            "例如 `python -m pip install --no-index /offline/wheels/onnxruntime_gpu-*.whl`。"
        ) from exc
    return onnxruntime.InferenceSession(model_path, providers=providers)

class FaceDetectorCompiler:
    @classmethod
    def INPUT_TYPES(s): return {"required": {"detector_model": (get_model_list("facedetection", ["pth"]),), "fp16": ("BOOLEAN", {"default": True}), "profile": (["dynamic", "static"], {"default": "dynamic"})}}
    RETURN_TYPES = ()
    FUNCTION = "compile_detector"
    CATEGORY = "FaceRestore/Compilers"
    OUTPUT_NODE = True
    def compile_detector(self, detector_model, fp16, profile):
        model_path = resolve_local_model("facedetection", detector_model, "detector_model", "retinaface.pth")
        onnx_path = os.path.splitext(model_path)[0] + ".onnx"
        if not os.path.exists(onnx_path):
            print(f"Compiling .pth to .onnx: {model_path}")
            cfg = {'out_channel': 64, 'name': 'mobilenet0.25'}
            net = RetinaFace(cfg=cfg)
            try: net.load_state_dict(torch.load(model_path, map_location="cpu"), strict=False)
            except Exception as e: print(f"Could not load PyTorch state_dict. Error: {e}"); return {"ui": {"text": ["PyTorch Load Error"]}}
            net.eval()
            dummy_input = _om.guarded_randn(1, 3, 640, 640)
            torch.onnx.export(net, dummy_input, onnx_path, verbose=False, 
                              input_names=['input'], output_names=['bbox', 'scores', 'landms'], 
                              opset_version=11,
                              dynamic_axes={'input' : {0 : 'batch_size'}, 'bbox' : {0 : 'batch_size'},
                                            'scores' : {0 : 'batch_size'}, 'landms' : {0 : 'batch_size'}})
        provider_options = create_provider_options(onnx_path, fp16, profile)
        print(f"Pre-compiling Detector TRT engine with options: {provider_options}")
        open_session(onnx_path, [("TensorrtExecutionProvider", provider_options)])
        return {"ui": {"text": ["Compilation successful"]}}

class FaceRestoreModelCompiler:
    @classmethod
    def INPUT_TYPES(s): return {"required": {"model_file": (get_model_list("facerestore_models", ["onnx"]),), "fp16": ("BOOLEAN", {"default": True}), "profile": (["dynamic", "static"], {"default": "dynamic"})}}
    RETURN_TYPES = ()
    FUNCTION = "compile_model"
    CATEGORY = "FaceRestore/Compilers"
    OUTPUT_NODE = True
    def compile_model(self, model_file, fp16, profile):
        model_path = resolve_local_model("facerestore_models", model_file, "model_file", "face_restore.onnx")
        provider_options = create_provider_options(model_path, fp16, profile)
        print(f"Pre-compiling Restorer TRT engine with options: {provider_options}")
        open_session(model_path, [("TensorrtExecutionProvider", provider_options)])
        return {"ui": {"text": ["Compilation successful"]}}

class FaceDetectorLoader:
    @classmethod
    def INPUT_TYPES(s): return {"required": {"detector_model": (get_model_list("facedetection", ["pth"]),), "fp16": ("BOOLEAN", {"default": True}), "profile": (["dynamic", "static"], {"default": "dynamic"})}}
    RETURN_TYPES = ("FACE_DETECTOR",)
    FUNCTION = "load_detector"
    CATEGORY = "FaceRestore/Loaders"
    def load_detector(self, detector_model, fp16, profile):
        model_path = resolve_local_model("facedetection", detector_model, "detector_model", "retinaface.pth")
        onnx_path = os.path.splitext(model_path)[0] + ".onnx"
        if not os.path.exists(onnx_path):
            print(f"Compiling .pth to .onnx: {model_path}")
            cfg = {'out_channel': 64, 'name': 'mobilenet0.25'}
            net = RetinaFace(cfg=cfg)
            try: net.load_state_dict(torch.load(model_path, map_location="cpu"), strict=False)
            except Exception as e: print(f"Could not load PyTorch state_dict. Error: {e}"); return (None,)
            net.eval()
            dummy_input = _om.guarded_randn(1, 3, 640, 640)
            torch.onnx.export(net, dummy_input, onnx_path, verbose=False, 
                              input_names=['input'], output_names=['bbox', 'scores', 'landms'], 
                              opset_version=11,
                              dynamic_axes={'input' : {0 : 'batch_size'}, 'bbox' : {0 : 'batch_size'},
                                            'scores' : {0 : 'batch_size'}, 'landms' : {0 : 'batch_size'}})
        provider_options = create_provider_options(onnx_path, fp16, profile)
        session = open_session(onnx_path, [("TensorrtExecutionProvider", provider_options), "CUDAExecutionProvider"])
        return ({"session": session},)

class FaceRestorerLoader:
    @classmethod
    def INPUT_TYPES(s): return {"required": {"model_file": (get_model_list("facerestore_models", ["onnx"]),), "fp16": ("BOOLEAN", {"default": True}), "profile": (["dynamic", "static"], {"default": "dynamic"})}}
    RETURN_TYPES = ("FACE_RESTORER",)
    FUNCTION = "load_restorer"
    CATEGORY = "FaceRestore/Loaders"
    def load_restorer(self, model_file, fp16, profile):
        model_path = resolve_local_model("facerestore_models", model_file, "model_file", "face_restore.onnx")
        provider_options = create_provider_options(model_path, fp16, profile)
        session = open_session(model_path, [("TensorrtExecutionProvider", provider_options), "CUDAExecutionProvider"])
        return ({"session": session},)

class FaceRestorerNode:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE",),
                "face_detector": ("FACE_DETECTOR",),
                "face_restorer": ("FACE_RESTORER",),
                "confidence": ("FLOAT", {"default": 0.5}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "restore_face"
    CATEGORY = "FaceRestore"

    def restore_face(self, image, face_detector, face_restorer, confidence):
        detector_session, restorer_session = face_detector["session"], face_restorer["session"]
        output_images = []
        total_frames = len(image)
        print(f"FaceRestore: Starting processing for {total_frames} frames.")

        for frame_idx, img_tensor in enumerate(image):
            original_image = np.clip(255. * img_tensor.cpu().numpy(), 0, 255).astype(np.uint8)
            
            preprocessed_data, resize = self.preprocess_detection(original_image)
            loc, conf, landms_onnx = detector_session.run(None, {detector_session.get_inputs()[0].name: preprocessed_data})
            boxes, landms = self.postprocess_detection(loc, conf, landms_onnx, resize, confidence)
            
            restored_image_pasted = original_image.copy()

            if boxes.shape[0] > 0:
                for i in range(len(boxes)):
                    aligned_face, M = self.align_face(original_image, landms[i].reshape((5, 2)), 512)
                    restored_face = self.run_restore(restorer_session, aligned_face)
                    restored_image_pasted = self.paste_back(restored_image_pasted, restored_face, M)
            
            output_images.append(torch.from_numpy(restored_image_pasted.astype(np.float32) / 255.0))
        
        print("FaceRestore: Processing finished.")
        return (_om.guarded_stack(output_images, 0),)

    def run_restore(self, session, aligned_face):
        input_name = session.get_inputs()[0].name
        bgr_aligned_face = aligned_face[:,:,::-1]
        np_img = (bgr_aligned_face.astype(np.float32) / 255.0) * 2.0 - 1.0
        np_img_transposed = np.expand_dims(np.transpose(np_img, (2, 0, 1)), 0)
        out = session.run(None, {input_name: np_img_transposed})[0][0]
        restored_img_bgr = (np.transpose(np.clip((out + 1.0) / 2.0, 0, 1), (1, 2, 0)) * 255)
        restored_img_rgb = restored_img_bgr[:,:,::-1]
        return restored_img_rgb.astype(np.uint8)

    def paste_back(self, image, restored_face, M):
        """
        Pastes the restored face back into the original image using a feathered elliptical mask
        to ensure seamless blending and avoid block artifacts.
        """
        inv_M = cv2.invertAffineTransform(M)
        h, w, _ = image.shape
        
        # Warp the restored face to its original position in the main image.
        # BORDER_CONSTANT with black prevents edge pixel smearing.
        restored_face_warped = cv2.warpAffine(restored_face, inv_M, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

        # --- Create a soft, feathered elliptical mask ---
        # 1. Start with a black canvas the size of the restored face.
        mask = np.zeros(restored_face.shape[:2], dtype=np.uint8)
        
        # 2. Define an ellipse in the center that approximates a face shape.
        face_center = (restored_face.shape[1] // 2, restored_face.shape[0] // 2)
        # Make the ellipse slightly narrower and taller to better fit a face.
        axes = (int(min(face_center) * 0.8), int(min(face_center) * 0.95))
        # Draw a solid white ellipse onto the black canvas.
        cv2.ellipse(mask, face_center, axes, 0, 0, 360, (255, 255, 255), -1)

        # 3. Apply a very strong Gaussian blur to feather the edges of the ellipse.
        # The kernel size must be odd. A large value creates a soft, gradual transition.
        blur_amount = 101
        mask_blur = cv2.GaussianBlur(mask, (blur_amount, blur_amount), 0)

        # 4. Warp the pre-feathered mask to the same position as the face.
        mask_warped = cv2.warpAffine(mask_blur, inv_M, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

        # Normalize the mask to be in the [0, 1] range for blending.
        mask_float = (mask_warped.astype(np.float32) / 255.0)[..., np.newaxis]

        # Blend the warped restored face and the original image using the soft mask.
        result_image = mask_float * restored_face_warped.astype(np.float32) + (1 - mask_float) * image.astype(np.float32)
        
        return result_image.astype(np.uint8)


    def preprocess_detection(self, img_np):
        target_size = 640
        h, w, _ = img_np.shape
        resize = target_size / max(h, w)
        resized_w, resized_h = int(w * resize), int(h * resize)
        img_resized = cv2.resize(img_np, (resized_w, resized_h))
        img_padded = np.zeros((target_size, target_size, 3), dtype=np.float32)
        img_padded[:resized_h, :resized_w, :] = img_resized[:,:,::-1]
        img_padded -= (104, 117, 123)
        return np.expand_dims(img_padded.transpose(2, 0, 1), 0), resize

    def postprocess_detection(self, loc, conf, landms, resize, confidence):
        cfg = {'min_sizes': [[16, 32], [64, 128], [256, 512]], 'steps': [8, 16, 32], 'variance': [0.1, 0.2], 'clip': False}
        priorbox = PriorBox(cfg, image_size=(640, 640))
        priors = priorbox.forward()
        boxes, scores, landms = decode(torch.from_numpy(loc).squeeze(0), priors, cfg['variance']), conf.squeeze(0)[:, 1], decode_landm(torch.from_numpy(landms).squeeze(0), priors, cfg['variance'])
        inds = np.where(scores > confidence)[0]
        boxes, landms, scores = boxes[inds], landms[inds], scores[inds]
        order = scores.argsort()[::-1].copy()
        boxes, landms, scores = boxes[order], landms[order], scores[order]
        dets = np.hstack((boxes.cpu().numpy(), scores[:, np.newaxis])).astype(np.float32, copy=False)
        keep = py_cpu_nms(dets, 0.4)
        dets, landms = dets[keep, :], landms[keep]
        dets[:, :4] /= resize
        landms /= resize
        return dets, landms.cpu().numpy()

    def align_face(self, img, landmarks, target_size):
        ref_landmarks = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float32) * (target_size / 112.0)
        M, _ = cv2.estimateAffinePartial2D(landmarks, ref_landmarks)
        return cv2.warpAffine(img, M, (target_size, target_size), borderMode=cv2.BORDER_REPLICATE), M

NODE_CLASS_MAPPINGS = {
    "FaceDetectorCompiler": FaceDetectorCompiler,
    "FaceRestoreModelCompiler": FaceRestoreModelCompiler,
    "FaceDetectorLoader": FaceDetectorLoader,
    "FaceRestorerLoader": FaceRestorerLoader,
    "FaceRestorerNode": FaceRestorerNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "FaceDetectorCompiler": "Face Detector Compiler",
    "FaceRestoreModelCompiler": "Face Restore Model Compiler",
    "FaceDetectorLoader": "Face Detector Loader",
    "FaceRestoreModelLoader": "Face Restore Model Loader",
    "FaceRestorerNode": "Face Restorer",
}
