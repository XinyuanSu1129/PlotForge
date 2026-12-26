"""离线样本和显式下载的版本化资源。导入与绘图均不联网。"""

import hashlib
import json
import os
import ssl
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT = Path(__file__).parent


def catalog():
    return json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))


def _digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resource(name, *, cache=None, download=False):
    """返回样本或校验过的缓存路径。仅显式 download=True 才下载缺失的 ZIP。"""
    entry = catalog()[name]
    if not name.endswith(".zip"):
        return ROOT / name
    base = Path(cache or os.getenv("PLOTFORGE_MAPS", Path.home() / ".cache" / "plotforge_maps"))
    dest = base / entry["sha256"] / name
    if dest.is_file() and _digest(dest) == entry["sha256"]:
        return dest
    if not download:
        raise FileNotFoundError(f"缓存缺失或损坏，请运行 resource({name!r}, download=True)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as folder:
        temp = Path(folder) / name
        # 部分 Python 发行版未配置系统 CA，仍保留系统或用户指定的证书。
        import certifi

        context = ssl.create_default_context()
        context.load_verify_locations(certifi.where())
        with urlopen(entry["source"], timeout=60, context=context) as source, temp.open("wb") as output:
            copyfileobj(source, output)
        if _digest(temp) != entry["sha256"]:
            raise ValueError(f"{name} 校验失败，请核对上游版本和 manifest.json")
        temp.replace(dest)
    return dest
