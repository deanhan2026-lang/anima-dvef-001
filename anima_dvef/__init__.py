# -*- coding: utf-8 -*-
"""anima-DVEF-001 · Deterministic Verdict Evidence Format

可复算的判定依据格式规范 —— 让「智能体做了什么判定、凭什么这么判、
别人能不能复算出来」变成一件格式化、可复算的事。

公开入口：
  - ``anima_dvef.verify_stdlib``   独立复算器（零第三方依赖）
  - ``anima_dvef.verify_cases``    判定单元复算器（真实事故脱敏样例）
  - ``anima_dvef.ed25519_pure``    Ed25519 纯标准库实现

命令行：
  anima-dvef-verify --vectors vectors_v0.2.json --reverse
  anima-dvef-cases

规范文本与回执模板随包分发于本包目录下。
"""
from __future__ import annotations

__version__ = "0.3.0"
__spec_name__ = "anima-DVEF-001"
__spec_version__ = "0.3"

__all__ = ["__version__", "__spec_name__", "__spec_version__"]
