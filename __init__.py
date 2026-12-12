import os
import folder_paths

# Register the facedetection models folder
facedetection_models_path = os.path.join(folder_paths.models_dir, "facedetection")
supported_extensions = {".pth", ".onnx"} # Use a set for efficiency

if "facedetection" not in folder_paths.folder_names_and_paths:
    if os.path.exists(facedetection_models_path):
        folder_paths.folder_names_and_paths["facedetection"] = ([facedetection_models_path], supported_extensions)
else:
    folder_paths.folder_names_and_paths["facedetection"][0].append(facedetection_models_path)
    # Union of sets to add new extensions
    folder_paths.folder_names_and_paths["facedetection"][1].update(supported_extensions)


print("[FaceRestore-Debug] Trying to import from .facerestore_batch_node")
from .facerestore_batch_node import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

print("[FaceRestore-Debug] Successfully imported MAPPINGS.")

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

print("[FaceRestore-Debug] __all__ set.")