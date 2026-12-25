import asyncio
import json
import random
from pathlib import Path
from io import BytesIO

from PIL import Image as PILImage
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.message_components import Image, Plain
from astrbot.api.star import Context, Star, StarTools


def pick_postcard(directory: Path):
    if directory is None or not directory.is_dir():
        return None
    files = sorted(p for p in directory.iterdir()
                   if p.is_file() and not p.is_symlink() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    if not files:
        return None
    info = {}
    try:
        data = json.loads((directory / "info.json").read_text(encoding="utf-8"))
        if isinstance(data, dict):
            info = data
    except (OSError, ValueError):
        pass
    random.shuffle(files)
    for path in files:
        try:
            with PILImage.open(path) as picture:
                if picture.width * picture.height > 25_000_000:
                    continue
                picture.thumbnail((1600, 1600))
                buf = BytesIO()
                picture.convert("RGB").save(buf, "JPEG", quality=92)
            return path.name, str(info.get(path.stem, info.get(path.name, "")))[:2000], buf.getvalue()
        except (OSError, ValueError, PILImage.DecompressionBombError):
            continue
    return None


class RandomPictures(Star):
    def __init__(self, context: Context, config: dict | None = None):
        super().__init__(context, config)
        self.directory = None

    async def initialize(self):
        self.directory = StarTools.get_data_dir("random_pictures") / "pictures"
        await asyncio.to_thread(self.directory.mkdir, parents=True, exist_ok=True)

    @filter.command("抽明信片")
    async def postcard(self, event: AstrMessageEvent):
        event.stop_event()
        try:
            result = await asyncio.to_thread(pick_postcard, self.directory)
            if result is None:
                result = await asyncio.to_thread(pick_postcard, Path(__file__).parent / "pictures")
            if result is None:
                yield event.plain_result("暂无可用明信片，请管理员添加图片。")
                return
            name, caption, picture = result
            yield event.chain_result([Plain(caption or f"明信片：{name}"), Image.fromBytes(picture)])
        except Exception as exc:
            self.logger.error("RandomPictures: postcard failure (%s)", type(exc).__name__)
            yield event.plain_result("明信片读取失败，请管理员检查日志。")
