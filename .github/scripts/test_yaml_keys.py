import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("yaml_keys", Path(__file__).with_name("check-yaml-keys.py"))
yaml_keys = importlib.util.module_from_spec(spec)
spec.loader.exec_module(yaml_keys)


class YamlKeys(unittest.TestCase):
    def test_text_cut_at_a_comma(self):
        text = "params:\n  - {name: scale, type: int, doc: Decimal digits, 0..8.}\n"
        self.assertEqual(yaml_keys.cut_keys(text), [(2, "0..8.")])

    def test_quoted_text_and_empty_values_that_are_meant(self):
        for text in ("- {name: scale, doc: 'Decimal digits, 0..8.'}\n",
                     "- {name: scale, default: ''}\n",
                     "- {name: scale, default: null}\n",
                     "book:\n  jp_rsu:\n",
                     "enum: [0, 1, 2]\n",
                     ""):
            self.assertEqual(yaml_keys.cut_keys(text), [], text)


if __name__ == "__main__":
    unittest.main()
