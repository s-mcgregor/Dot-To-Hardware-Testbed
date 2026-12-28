import json
import time
import tkinter as tk
import unittest
from receiver_viewer import Scope, parse_line


class ReceiverTests(unittest.TestCase):
    def test_protocols(self):
        values, linked = parse_line(json.dumps({'channels': [192, 992, 1792, 0] * 4}))
        self.assertTrue(linked)
        self.assertEqual(values[:4], [0, .5, 1, 0])
        values, linked = parse_line('CH1..4 (unit): 0 | RAW ticks: ' + str([992] * 8))
        self.assertEqual(values, [.5] * 8 + [0] * 8)
        self.assertEqual(parse_line('{"link":false}'), ([0] * 16, False))
        self.assertIsNone(parse_line('MicroPython ready'))
        with self.assertRaises(ValueError):
            parse_line('{"channels":[9999,0,0,0,0,0,0,0]}')

    def test_live_disconnect_and_timeout(self):
        root = tk.Tk()
        root.withdraw()
        scope = Scope(root)
        try:
            scope.stop = object()
            source = scope.stop
            scope.events.put((source, (time.monotonic(), ([1] * 16, True))))
            scope.tick()
            self.assertEqual(scope.values, [1] * 16)
            scope.last_rx = time.monotonic() - .6
            scope.tick()
            self.assertEqual(scope.values, [0] * 16)
            scope.events.put((source, (time.monotonic(), ([1] * 16, False))))
            scope.tick()
            self.assertEqual(scope.values, [0] * 16)
            scope.stop = None
            scope.disconnect()
            scope.events.put((source, (time.monotonic(), ([1] * 16, True))))
            scope.tick()
            self.assertEqual(scope.values, [0] * 16)
        finally:
            scope.stop = None
            scope.close()


if __name__ == '__main__':
    unittest.main()
