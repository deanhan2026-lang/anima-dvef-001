# -*- coding: utf-8 -*-
"""anima-DVEF-001 数据文件定位（pip 安装后仍能找到样本库）。

背景：`verify_stdlib.py` / `verify_cases.py` 原本用同目录相对路径找
`vectors_v0.2.json` / `cases/cases_v1.json`。一旦通过 pip 安装，
模块落在 site-packages 而数据文件落在别处，相对路径就断了。

本模块按优先级给出候选位置，让脚本在三种场景下都能工作：
  1. 源码树（git clone 后原地运行）—— 脚本同目录
  2. pip 安装（site-packages）—— ../../share/anima-dvef/ 等相对 site-packages 的位置
  3. 环境变量覆盖 —— ANIMA_DVEF_DATA_DIR

约定：**不静默回退到任何随机文件**。找不到就抛错并打印全部尝试过的路径，
因为「找不到数据」必须表现为失败，绝不能变成「用了错误的样本库」。
"""
import os
import sys

__all__ = [
    "DATA_DIR_ENV",
    "candidate_data_dirs",
    "find_data_dir",
    "resolve_data_file",
]

DATA_DIR_ENV = "ANIMA_DVEF_DATA_DIR"


def _here():
    return os.path.dirname(os.path.abspath(__file__))


def candidate_data_dirs():
    """返回候选数据目录，按优先级排序（靠前的更可信）。"""
    cands = []

    env = os.environ.get(DATA_DIR_ENV)
    if env:
        cands.append(("env:%s" % DATA_DIR_ENV, env))

    here = _here()

    # 1) pip 安装：本模块作为 anima_dvef 包成员时，数据就在包目录下
    cands.append(("package", here))

    # 2) 源码树：脚本/模块同目录（git clone 原地运行）
    cands.append(("source-tree", here))
    cands.append(("source-tree/cases", os.path.join(here, "cases")))

    # 3) site-packages 的兄弟 share 目录（部分安装器会把 data-files 放这）
    cur = here
    for _ in range(6):
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
        cands.append(("installed:%s" % cur, os.path.join(cur, "share", "anima-dvef")))

    # 3) 常见系统前缀兜底
    for prefix in (sys.prefix, getattr(sys, "base_prefix", sys.prefix)):
        cands.append(("prefix:%s" % prefix, os.path.join(prefix, "share", "anima-dvef")))

    return cands


def find_data_dir(required_file=None):
    """定位数据目录。

    required_file: 若给出，只认包含该文件的目录。
    返回 (目录路径, 来源描述)；找不到返回 (None, 诊断文本)。
    """
    tried = []
    for origin, path in candidate_data_dirs():
        if not path or not os.path.isdir(path):
            tried.append("%s -> %s (not a dir)" % (origin, path))
            continue
        if required_file:
            target = os.path.join(path, required_file)
            if os.path.isfile(target):
                return path, origin
            tried.append("%s -> %s (missing %s)" % (origin, path, required_file))
        else:
            return path, origin
    return None, "\n".join(tried)


def resolve_data_file(filename):
    """定位数据文件，返回绝对路径。

    找不到就抛 FileNotFoundError，并附带全部尝试过的位置 ——
    宁可让下游 agent 看到清晰的失败原因，也不要给它一个错误的样本库。
    """
    # 若调用方已给绝对路径或 cwd 下就有，直接用
    if os.path.isabs(filename) and os.path.isfile(filename):
        return filename
    if os.path.isfile(filename):
        return os.path.abspath(filename)

    d, origin = find_data_dir(required_file=filename)
    if d:
        return os.path.join(d, filename)

    raise FileNotFoundError(
        "anima-DVEF: 找不到数据文件 %r。\n"
        "已尝试:\n%s\n"
        "解决方式: 设置环境变量 %s 指向含该文件的目录。"
        % (filename, origin, DATA_DIR_ENV)
    )


if __name__ == "__main__":  # pragma: no cover - 诊断用
    d, origin = find_data_dir()
    print("data_dir =", d)
    print("origin   =", origin)
