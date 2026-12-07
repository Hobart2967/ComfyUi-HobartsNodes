import os
import shutil
import hashlib
import folder_paths
from comfy_api.latest import ComfyExtension, IO, Types
from typing_extensions import override

class StringToFile3D(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="StringToFile3D",
            display_name="String to File 3D",
            category="3d",
            inputs=[
                IO.String.Input("file_path", default=""),
            ],
            outputs=[
                IO.File3DAny.Output(display_name="model_3d"),
            ],
        )

    @classmethod
    def execute(cls, file_path: str) -> IO.NodeOutput:
        clean_path = file_path.strip().strip('"').strip("'")
        if not os.path.isfile(clean_path):
            raise FileNotFoundError(f"3D file not found: {clean_path}")

        # Stage external files into ComfyUI's temp folder so /api/view can serve them
        temp_dir = folder_paths.get_temp_directory()
        os.makedirs(temp_dir, exist_ok=True)
        ext = os.path.splitext(clean_path)[1]
        short_hash = hashlib.md5(clean_path.encode("utf-8")).hexdigest()[:8]
        staged_name = f"hobart_{short_hash}_{os.path.basename(clean_path)}"
        staged_path = os.path.join(temp_dir, staged_name)

        if os.path.abspath(clean_path) != os.path.abspath(staged_path):
            shutil.copy2(clean_path, staged_path)

        return IO.NodeOutput(Types.File3D(staged_path))

class ComfyHobartExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [StringToFile3D]

async def comfy_entrypoint() -> ComfyHobartExtension:
    return ComfyHobartExtension()