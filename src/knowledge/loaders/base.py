from pathlib import Path
from typing import Tuple


class BaseLoader:
    """文档加载器基类：把某种格式的文件解析为纯文本。

    子类只需声明 `extensions`（支持的文件后缀）与 `doc_type`，
    并实现 `load` 方法。
    """
    extensions: Tuple[str, ...] = ()
    doc_type: str = "text"

    def can_handle(self, filename: str) -> bool:
        return filename.lower().endswith(self.extensions)

    def load(self, path: Path) -> str:
        raise NotImplementedError
