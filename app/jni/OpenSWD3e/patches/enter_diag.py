#!/usr/bin/env python3
# 向 map_cache.cpp 注入定位日志：
#  FUNC_OPEN : 在函数开括号 { 之后插入（插在签名与 { 之间会编译报错）。
#  AFTER     : 在锚点行之后插入。
#  BEFORE    : 在锚点行之前插入。
# 用于把 GetCachedMap 内部 504~627 段切开，定位 hang 点。
import sys

# 开括号 { 之后插入（M/N/O 入口 + G0 进入 GetCachedMap + W0 进入 PaintWorld）
FUNC_OPEN = [
    ("void MapCache::DecompressMap(", 'LogInfo(u8"DIAG-M: enter DecompressMap");'),
    ("void MapCache::DecompressMsf3(", 'LogInfo(u8"DIAG-N: enter DecompressMsf3");'),
    ("const u8* MapCache::OpenUnit(", 'LogInfo(u8"DIAG-O: enter OpenUnit");'),
    ("const u8* MapCache::GetCachedMap(", 'LogInfo(u8"DIAG-G0: enter GetCachedMap");'),
    ("void FieldView::PaintWorld(", 'LogInfo(u8"DIAG-W0: enter PaintWorld");'),
]

# 锚点行之后插入
AFTER = [
    ("u32 bytes = table.Size();", 'LogInfo(u8"DIAG-G1: bytes computed");'),
    ("table.Read(slots.data(), read);", 'LogInfo(u8"DIAG-G2: table.Read done");'),
    ("this->ReadUnitBytes(base, size, legacy, needed);", 'LogInfo(u8"DIAG-G3: ReadUnitBytes done");'),
    ("u32 free = 0;", 'LogInfo(u8"DIAG-G4: evict loop exited");'),
    # PaintWorld / Paint 渲染分段：W1 after DrawOverlays / W3 after DrawRoles /
    # W4 after DrawSprites / W5 after PaintWorld() 返回（进 DrawOnMapScreen）
    ("this->DrawOverlays();", 'LogInfo(u8"DIAG-W1: after DrawOverlays");'),
    ("this->DrawRoles();", 'LogInfo(u8"DIAG-W3: after DrawRoles");'),
    ("this->DrawSprites();", 'LogInfo(u8"DIAG-W4: after DrawSprites");'),
    ("this->PaintWorld();", 'LogInfo(u8"DIAG-W5: after PaintWorld call");'),
]

# 锚点行之前插入
BEFORE = [
    ("this->DecompressMap(static_cast<int>(free), base, size, legacy, needed);",
     'LogInfo(u8"DIAG-G5: before DecompressMap tail");'),
]

path = sys.argv[1]
lines = open(path, encoding="utf-8").read().split("\n")
out = []
prev_sig = None
for ln in lines:
    stripped = ln.strip()
    # BEFORE：行前插入
    for key, msg in BEFORE:
        if key in ln:
            out.append("        " + msg)
            break
    out.append(ln)
    # AFTER：行后插入
    for key, msg in AFTER:
        if key in ln:
            out.append("        " + msg)
            break
    # FUNC_OPEN：遇到单独 { 行时，对最近的签名在 { 后插入
    sig = None
    for key, _ in FUNC_OPEN:
        if key in ln:
            sig = key
            break
    if stripped == "{" and prev_sig is not None:
        for key, msg in FUNC_OPEN:
            if key == prev_sig:
                out.append("        " + msg)
                break
        prev_sig = None
    else:
        prev_sig = sig
open(path, "w", encoding="utf-8").write("\n".join(out))
