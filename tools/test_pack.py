import json, tempfile, unittest
from pathlib import Path
from pack import split, assemble

class PackTest(unittest.TestCase):
    def test_roundtrip_and_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            src=base/"sample.pmtiles"
            src.write_bytes(bytes(range(251))*100)
            parts=base/"parts"
            m=split(src,parts,1024)
            self.assertGreater(len(m["parts"]),1)
            target=assemble(parts/"manifest.json",base/"result")
            self.assertEqual(src.read_bytes(),target.read_bytes())
            part=parts/m["parts"][0]["name"]
            part.write_bytes(b"x"+part.read_bytes()[1:])
            with self.assertRaises(ValueError):
                assemble(parts/"manifest.json",base/"result")
            self.assertEqual(src.read_bytes(),target.read_bytes())
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            m=base/"manifest.json"
            m.write_text(json.dumps({"schemaVersion":1,"name":"../escape","parts":[{}]}))
            with self.assertRaises(ValueError):
                assemble(m,base/"result")

if __name__=="__main__":
    unittest.main()