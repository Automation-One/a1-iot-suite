from .simple_connection import SimpleConnection


def _parse_number(value):
    # Only parse text. Calling int() on a float would discard its fraction.
    if isinstance(value, (str, bytes, bytearray)):
        for convert in (int, float):
            try:
                return convert(value)
            except ValueError:
                continue
    return value


class ConversionConnection(SimpleConnection):
    def __init__(self, handler, config):
        super().__init__(handler, config)
        self.conversion = str(config.get("conversion", "none")).lower()
        if self.conversion not in ("none", "int", "float", "string", "auto"):
            raise ValueError(f"Unknown conversion: {self.conversion}")

    def transform_value(self, value):
        if self.conversion == "int":
            value = int(value)
        elif self.conversion == "float":
            value = float(value)
        elif self.conversion == "string":
            if isinstance(value, (bytes, bytearray)):
                return value.decode("utf-8")
            return str(value)
        elif self.conversion == "auto":
            value = _parse_number(value)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return value

        return super().transform_value(value)
