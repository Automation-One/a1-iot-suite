import unittest

from AutomationOne import Handler


class ConversionConnectionTests(unittest.TestCase):
    def setUp(self):
        self.handler = Handler()
        for name in ("a", "b", "out"):
            self.assertTrue(self.handler.parseNode({"name": name}))
        self.nodes = self.handler.nodes

    def connect(self, source="a", **options):
        config = {"name": "convert", "type": "conversion", "in": source, "out": "out"}
        self.assertTrue(self.handler.parseConnection({**config, **options}))

    def test_convert_before_scaling(self):
        self.connect(conversion="float", factor=2, offset=1)
        self.nodes["a"].setValue("12.5")
        self.assertEqual(self.nodes["out"].getValue(), 26.0)

    def test_string(self):
        self.connect(conversion="string")
        self.nodes["a"].setValue(42)
        self.assertEqual(self.nodes["out"].getValue(), "42")
        self.nodes["a"].setValue(b"ready")
        self.assertEqual(self.nodes["out"].getValue(), "ready")

    def test_auto(self):
        self.connect(conversion="auto")
        for value, expected in (
            ("12", 12),
            (b"2.5", 2.5),
            ("offline", "offline"),
            (1.5, 1.5),
            (True, True),
        ):
            with self.subTest(value=value):
                self.nodes["a"].setValue(value)
                result = self.nodes["out"].getValue()
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_default_does_not_parse_strings(self):
        self.connect()
        self.nodes["a"].setValue("007")
        self.assertEqual(self.nodes["out"].getValue(), "007")

    def test_simple_connection_still_passes_text_through(self):
        self.connect(type="simple", factor=2, offset=1)
        self.nodes["a"].setValue("12.5")
        self.assertEqual(self.nodes["out"].getValue(), "12.5")

    def test_multiple_inputs(self):
        self.nodes["b"].setValue("5")
        self.connect(["a", "b"], conversion="int")
        self.nodes["a"].setValue("3")
        self.assertEqual(self.nodes["out"].getValue(), [3, 5])

    def test_invalid_input_does_not_overwrite_last_result(self):
        self.nodes["b"].setValue("5")
        self.connect(["a", "b"], conversion="int", as_dictionary=True)
        self.nodes["a"].setValue("3")
        self.assertEqual(self.nodes["out"].getValue(), {"a": 3, "b": 5})
        with self.assertLogs("AutomationOne", level="ERROR"):
            self.nodes["b"].setValue("invalid")
        self.assertEqual(self.nodes["out"].getValue(), {"a": 3, "b": 5})

    def test_unknown_conversion_is_rejected(self):
        config = {
            "name": "bad",
            "type": "conversion",
            "in": "a",
            "out": "out",
            "conversion": "unknown",
        }
        with self.assertLogs("AutomationOne", level="ERROR") as logs:
            self.assertFalse(self.handler.parseConnection(config))
        self.assertIn("Unknown conversion", logs.output[0])
        self.assertFalse(self.nodes["a"].onChangeConnections)
