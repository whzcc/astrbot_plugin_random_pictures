import ast
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
import json, random

# Pure function tested without loading AstrBot.
tree=ast.parse(Path("main.py").read_text())
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="pick_postcard")
namespace={"Path":Path,"PILImage":Image,"BytesIO":io.BytesIO,"json":json,"random":random}
exec(compile(ast.Module(body=[fn],type_ignores=[]),"main.py","exec"),namespace)
pick=namespace["pick_postcard"]

class PostcardTest(unittest.TestCase):
    def test_empty(self):
        with TemporaryDirectory() as tmp: self.assertIsNone(pick(Path(tmp)))
    def test_noncontiguous_and_malformed(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"bad.jpg").write_bytes(b"bad")
            Image.new("RGB",(40,40)).save(p/"9.png")
            (p/"info.json").write_text('{"9":"hello"}')
            name,caption,data=pick(p)
            self.assertEqual((name,caption),("9.png","hello"))
            self.assertEqual(Image.open(io.BytesIO(data)).format,"JPEG")
