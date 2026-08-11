"""ComfyUI-video-metadata-remover — 基于官方 SaveVideo 的保存节点 + 元数据开关。

完整复刻官方 comfy_extras/nodes_video.py 的 SaveVideo（v3 ComfyNode 风格）：
- video：VIDEO 输入（官方 Input.Video 对象，兼容 VideoFromComponents / VideoFromFile）
- filename_prefix / format / codec 参数与官方完全一致
- 新增 save_metadata 开关（默认 False = 不保存元数据）：
  关闭时 metadata=None 传给 video.save_to，视频文件不含任何 workflow 信息；
  开启时按官方方式写入 extra_pnginfo + prompt。
- 与全局 --disable-metadata 联动；预览用官方 ui.PreviewVideo。
"""

import os

import folder_paths
from comfy_api.latest import io, ui, Input, Types
from comfy.cli_args import args


class SaveVideoNoMetadata(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SaveVideoNoMetadata",
            display_name="Save video with no metadata",
            category="video",
            description="Saves the input videos to your ComfyUI output directory, with an option to strip all workflow metadata.",
            inputs=[
                io.Video.Input("video", tooltip="The video to save."),
                io.String.Input(
                    "filename_prefix",
                    default="video/ComfyUI",
                    tooltip="The prefix for the file to save. This may include formatting information such as %date:yyyy-MM-dd% or %Empty Latent Image.width% to include values from nodes.",
                ),
                io.Combo.Input(
                    "format",
                    options=Types.VideoContainer.as_input(),
                    default="auto",
                    tooltip="The format to save the video as.",
                ),
                io.DynamicCombo.Input(
                    "codec",
                    options=[
                        io.DynamicCombo.Option("auto", []),
                        io.DynamicCombo.Option(
                            "h264",
                            [
                                io.DynamicCombo.Input(
                                    "encoding",
                                    display_name="encoding mode",
                                    options=[
                                        io.DynamicCombo.Option("auto", []),
                                        io.DynamicCombo.Option(
                                            "re-encode",
                                            [io.Float.Input(
                                                "crf",
                                                default=23.0,
                                                min=0.0,
                                                max=51.0,
                                                step=1.0,
                                                tooltip="Lower values produce higher quality and larger files.",
                                            )],
                                        ),
                                    ],
                                    optional=True,
                                    tooltip="Automatic preserves compatible H.264 streams. Re-encode applies a custom CRF.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="The codec to use for the video.",
                ),
                io.Boolean.Input(
                    "save_metadata",
                    default=False,
                    tooltip="When enabled, the workflow prompt and extra info are saved into the video metadata. Disabled by default.",
                ),
            ],
            hidden=[io.Hidden.prompt, io.Hidden.extra_pnginfo],
            is_output_node=True,
            outputs=[io.Video.Output("video")],
        )

    @classmethod
    def execute(cls, video: Input.Video, filename_prefix, format: str, codec, save_metadata: bool) -> io.NodeOutput:
        codec_name = codec["codec"]
        encoding = codec.get("encoding") or {}
        width, height = video.get_dimensions()
        full_output_folder, filename, counter, subfolder, filename_prefix = folder_paths.get_save_image_path(
            filename_prefix,
            folder_paths.get_output_directory(),
            width,
            height
        )

        # 元数据：默认不写（metadata=None）；开启时按官方方式组装，并受全局 --disable-metadata 约束
        saved_metadata = None
        if save_metadata and not getattr(args, "disable_metadata", False):
            metadata = {}
            if cls.hidden.extra_pnginfo is not None:
                metadata.update(cls.hidden.extra_pnginfo)
            if cls.hidden.prompt is not None:
                metadata["prompt"] = cls.hidden.prompt
            if len(metadata) > 0:
                saved_metadata = metadata

        file = f"{filename}_{counter:05}_.{Types.VideoContainer.get_extension(format)}"
        video.save_to(
            os.path.join(full_output_folder, file),
            format=Types.VideoContainer(format),
            codec=codec_name,
            metadata=saved_metadata,
            crf=encoding.get("crf"),
        )

        return io.NodeOutput(video, ui=ui.PreviewVideo([ui.SavedResult(file, subfolder, io.FolderType.output)]))
