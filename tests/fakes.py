class FakeDevice:
    def __init__(self, lines):
        self.lines = iter(lines)
        self.events = []

    def command(self, command, timeout=5):
        self.events.append({"tx": command})
        if command == "temp degc refresh":
            return "ack temp degc refresh: 27.5"
        if command == "status":
            return "ack status ok"
        return "ack " + command

    def send(self, command):
        self.events.append({"tx": command})

    def drain(self, seconds):
        pass

    def line(self):
        return next(self.lines, b"end\r\n")
