#!/usr/bin/env python3
# 在指定 cpp 的三个 MapCache 函数开括号 `{` 之后插入 DIAG 入口日志。
# 必须插在 `{` 之后：若用 sed 插在函数签名行与 `{` 之间，编译器会报
# "expected function body after function declarator"。
import sys

TARGETS = [
    ("void MapCache::DecompressMap(", 'LogInfo(u8"DIAG-M: enter DecompressMap");'),
    ("void MapCache::DecompressMsf3(", 'LogInfo(u8"DIAG-N: enter DecompressMsf3");'),
    ("const u8* MapCache::OpenUnit(", 'LogInfo(u8"DIAG-O: enter OpenUnit");'),
]

path = sys.argv[1]
lines = open(path, encoding="utf-8").read().split("\n")
out = []
prev_sig = None
for ln in lines:
    out.append(ln)
    stripped = ln.strip()
    sig = None
    for key, _ in TARGETS:
        if key in ln:
            sig = key
            break
    if stripped == "{" and prev_sig is not None:
        for key, msg in TARGETS:
            if key == prev_sig:
                out.append("        " + msg)
                break
        prev_sig = None
    else:
        prev_sig = sig
open(path, "w", encoding="utf-8").write("\n".join(out))
