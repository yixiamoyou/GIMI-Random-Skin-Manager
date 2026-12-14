"""Collect package-local shader dependencies without changing source paths."""
import os
from pathlib import Path, PureWindowsPath
import re

from fast_switch_profile import UnsupportedSkin
from safe_fs import checked_path


STAGES={'vs','hs','ds','gs','ps','cs'}
STATE_KEYS={
    'flags','max_executions_per_frame','blend','alpha','mask','alpha_to_coverage','sample_mask',
    'blend_state_merge','depth_enable','depth_write_mask','depth_func','stencil_enable',
    'stencil_read_mask','stencil_write_mask','stencil_front','stencil_back','stencil_ref',
    'depth_stencil_state_merge','fill','cull','front','depth_bias','depth_bias_clamp',
    'slope_scaled_depth_bias','depth_clip_enable','scissor_enable','multisample_enable',
    'antialiased_line_enable','rasterizer_state_merge','topology','sampler',
    *(f'{key}[{index}]' for key in ('blend','alpha','mask') for index in range(8)),
    *(f'blend_factor[{index}]' for index in range(4)),
}
INCLUDE=re.compile(r'^\s*#\s*include\b([^\r\n]*)',re.M)
MAX_SHADER_DEPENDENCIES=64
MAX_SHADER_FILE=1024*1024


class ShaderAssets:
    def __init__(self,root):
        self.root=root
        self.files={}

    def source(self,base,name):
        relative=PureWindowsPath(name.strip('"'))
        if relative.drive or relative.root or relative.is_reserved() or not relative.parts:
            raise UnsupportedSkin(f'皮肤文件夹之外的着色器路径 · {name[:120]}')
        # Includes may point at a sibling folder, provided every component stays within this skin.
        target=Path(os.path.normpath(base.joinpath(*relative.parts)))
        try:
            for index in range(1,len(relative.parts)):
                component=Path(os.path.normpath(base.joinpath(*relative.parts[:index])))
                if component!=self.root:checked_path(self.root,component)
            target=checked_path(self.root,target)
        except ValueError as exc:
            raise UnsupportedSkin(f'皮肤文件夹之外或链接的着色器路径 · {name[:120]}') from exc
        label=target.relative_to(self.root)
        if label in self.files:
            return label
        if len(self.files)>=MAX_SHADER_DEPENDENCIES:
            raise UnsupportedSkin('皮肤引用的着色器文件过多。')
        if target.suffix.casefold() not in ('.hlsl','.hlsli','.fxh','.fx'):
            raise UnsupportedSkin(f'不支持的着色器文件格式 · {name[:120]}')
        try:
            with target.open('rb') as file:
                raw=file.read(MAX_SHADER_FILE+1)
        except OSError as exc:
            raise UnsupportedSkin(f'无法读取着色器文件 · {name[:120]}') from exc
        if len(raw)>MAX_SHADER_FILE:
            raise UnsupportedSkin(f'着色器文件过大 · {name[:120]}')
        text=re.sub(r'\\\r?\n','',raw.decode('utf-8-sig'))
        text=re.sub(r'/\*.*?\*/',' ',text,flags=re.S)
        self.files[label]=target
        for include in INCLUDE.finditer(text):
            match=re.fullmatch(r'\s*"([^"\n]+)"\s*(?://.*)?',include[1])
            if match is None:
                raise UnsupportedSkin(f'无法解析的着色器 include · {name[:120]}')
            self.source(target.parent,match[1])
        return label
