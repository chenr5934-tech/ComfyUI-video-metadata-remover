# ComfyUI-video-metadata-remover

ComfyUI 自定义节点：**Save video with no metadata** — 基于官方原生 `Save Video` 节点的视频保存节点，完整保留官方行为（VIDEO 输入、格式/编码器选择、计数器命名、视频预览），额外增加一个 **save_metadata 开关**控制是否把 workflow 元数据写入视频。

## 特性

- 🎬 **与官方 SaveVideo 完全一致**：输入 `VIDEO`（官方视频对象，兼容 `VideoFromComponents` / `VideoFromFile`），参数 `filename_prefix` / `format` / `codec` 照抄官方实现
- 🔀 **save_metadata 开关（默认 False = 不保存元数据）**
  - 关闭：`metadata=None` 传给 `video.save_to`，输出视频不含任何 workflow / prompt 信息
  - 开启：按官方方式写入 `extra_pnginfo`（workflow 等）+ `prompt`
  - 与全局 `--disable-metadata` 联动（全局禁用时即使开关打开也不写）
- 📁 官方计数器命名 `前缀_00001_.扩展名`，支持 `%date:yyyy-MM-dd%` 等注解
- ▶️ 视频预览：返回 `ui.PreviewVideo`，运行完成后节点下方直接播放
- 🔧 基于官方 v3 节点 API（`comfy_api.latest`），与 ComfyUI 0.31+ 原生视频管线一致

## 安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/chenr5934-tech/ComfyUI-video-metadata-remover.git
# 或直接把 ComfyUI-video-metadata-remover 文件夹复制到 custom_nodes 目录
```

重启 ComfyUI，节点搜索框输入 `Save video with no metadata` 即可找到（分类：video）。

无额外 Python 依赖（使用 ComfyUI 自带的 `PyAV` / `comfy_api`）。

## 参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `video` | VIDEO | - | 要保存的视频（接视频生成/解码节点的 video 输出） |
| `filename_prefix` | STRING | `video/ComfyUI` | 文件名前缀，支持 `%date:yyyy-MM-dd%` 等格式化注解 |
| `format` | COMBO | `auto` | `auto` / `mp4` / `webm` / `mkv` / `gif` |
| `codec` | DynamicCombo | `auto` | `auto` / `h264`（`auto` 或 `re-encode` + `crf`） |
| `save_metadata` | BOOLEAN | **False** | 是否把 workflow 元数据写入视频（核心开关） |

## 说明与边界

- 与官方 `SaveVideo` 同机制：实际编码由 ComfyUI 的 `video.save_to()` 完成（PyAV），画质/格式行为与官方节点完全一致，本节点只控制**是否写入元数据**。
- 关闭元数据时不写 `prompt` / `workflow` 等容器 metadata；MP4 容器通常还会带编码器写入的信息，如需彻底抹除可再配合 exiftool / ffmpeg。
- 若视频已带 C2PA 等编码器级隐藏信息，本节点无法清除。
- 本节点是 v3（`ComfyNode`）风格，需要 ComfyUI 0.31+（官方 `Save Video` 节点同款架构）。

## 测试

```bash
python test-video-metadata-remover.py
```

冒烟测试 stub 掉 `comfy_api.latest` / `folder_paths` / `comfy.cli_args`，验证：save_metadata 开关（metadata=None vs 含 workflow+prompt）、codec/crf 透传、格式扩展名、全局 `--disable-metadata` 优先、老版本兼容（getattr 容错）、PreviewVideo 预览返回。
