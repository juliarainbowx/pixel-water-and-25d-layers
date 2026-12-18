"""Small synthetic layers exercise the offline Codex workflow without a game engine."""
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pixel_layer_utils as u
from qa_walk_depth import validate_scene


class Layers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_depth_round_trip(self):
        path = self.root / "depth.png"
        raw = bytearray([0, 0, 0, 255] * 2 + [0, 0, 0, 0])
        data = u.encode_depth_v2(raw, canopy_mask=[True, False, False],
                                 exact_depth=[201, 202, 0], w=3, h=1)
        u.save_png(data, 3, 1, 4, path)
        self.assertEqual(u.load_rgba(path, 3, 1),
                         bytes([100,128,255,255, 101,0,0,255, 0,0,0,0]))
        with self.assertRaises(ValueError):
            u.load_rgba(path, 1, 3)

    def test_missing_alpha(self):
        path = self.root / "failed.png"
        u.save_png(bytes(12), 2, 2, 3, path)
        with self.assertRaisesRegex(ValueError, "alpha"):
            u.load_rgba(path, 2, 2)

    def test_water_moves_only_inside_mask(self):
        w, h = 80, 48
        base = bytearray([59, 120, 151] * w * h)
        mask = bytearray([0, 0, 0] * w * h)
        for y in range(15, h):
            for x in range(w):
                i = 3 * (y*w + x)
                mask[i:i+3] = bytes((192, 64 + 2*(y-15), 255))
        frames = [u.render_water_frame(base, mask, t, w, h) for t in (0, .5, 1, 1.5)]
        self.assertEqual(len({bytes(frame) for frame in frames}), 4)
        for frame in frames:
            self.assertEqual(frame[:15*w*3], base[:15*w*3])
        out = self.root / "qa.png"
        u.save_4frame_qa_strip(base, mask, out, crop=(0, 0, w, h), w=w, h=h)
        with Image.open(out) as sheet:
            self.assertEqual(sheet.size, ((2*w+4)*2, (2*h+4)*2))

    def test_playable_bank(self):
        w, h = 640, 360
        base, walk, depth = [self.root / name for name in ("base.png", "walk.png", "depth.png")]
        u.save_png(bytes([99, 122, 133] * w * h), w, h, 3, base)
        u.save_png(bytes(w*h*4), w, h, 4, depth)
        land = bytearray([255, 0, 40] * (w*180) + [0, 0, 0] * (w*180))
        u.save_png(u.encode_walk_sdf(land), w, h, 3, walk)
        meta = self.root / "anchors.json"
        meta.write_text('{"spawn":{"x":200,"y":54},"actors":[{"id":"swimmer","x":90,"y":280}]}')
        result = validate_scene(base, walk, depth, meta, self.root / "overlay.png")
        self.assertTrue(result["walk_is_sdf"] and result["depth_is_v2"])
        self.assertEqual(result["components"], 1)
        self.assertEqual(result["leg_clip_alerts"] + result["elev_cliff_alerts"], 0)
        self.assertEqual([a["anchor"] for a in result["anchor_alerts"]], ["npc:swimmer"])
