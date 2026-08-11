"""ComfyUI-video-metadata-remover

Save video with no metadata — 基于官方 SaveVideo 节点的视频保存节点，
增加 save_metadata 开关控制是否把 workflow 元数据写入视频。
"""

from comfy_api.latest import ComfyExtension

from .nodes import SaveVideoNoMetadata


class VideoMetadataRemoverExtension(ComfyExtension):
    async def get_node_list(self):
        return [SaveVideoNoMetadata]


async def comfy_entrypoint():
    return VideoMetadataRemoverExtension()


__all__ = ["SaveVideoNoMetadata", "comfy_entrypoint"]
