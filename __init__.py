"""Native ComfyUI V3 entry point for Depth Anything V3."""

from typing_extensions import override

from comfy_api.latest import ComfyExtension, io

from .nodes import NODE_CLASSES


class DepthAnythingV3Extension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return NODE_CLASSES


async def comfy_entrypoint() -> DepthAnythingV3Extension:
    return DepthAnythingV3Extension()


__all__ = ["comfy_entrypoint"]
