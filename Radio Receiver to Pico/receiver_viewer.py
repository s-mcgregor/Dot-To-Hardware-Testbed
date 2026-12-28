"""Laptop CRSF scope. Run with Python; pyserial is optional until connecting."""
import argparse
import ast
from collections import deque
import json
import queue
from pathlib import Path
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '.receiver_deps'))


def parse_line(line):
    """Accept the Pico bridge JSON or the original crsf_reader print format."""
    if line.startswith('{'):
        data = json.loads(line)
        if data.get('link') is False:
            return [0.0] * 16, False
        ticks = data['channels']
    elif '| RAW ticks:' in line:
        ticks = ast.literal_eval(line.split('| RAW ticks:', 1)[1].strip())
    else:
        return None
    if not isinstance(ticks, list) or len(ticks) not in (8, 16):
        raise ValueError('Expected 8 or 16 channels')
    if any(type(t) not in (int, float) or not 0 <= t <= 2047 for t in ticks):
        raise ValueError('Invalid channel ticks')
    values = [max(0.0, min(1.0, (t - 192) / 1600)) for t in ticks]
    return values + [0.0] * (16 - len(values)), True


class Scope:
    def __init__(self, root, port=None):
        self.root = root
        root.title('TX16S • Receiver Scope')
        root.geometry('1280x850')
        root.configure(bg='#101827')
        self.events = queue.Queue(maxsize=200)
        self.stop = None
        self.values = [0.0] * 16
        self.last_rx = None
        self.link = False
        self.history = deque(maxlen=2000)
        self.started = time.monotonic()
        self.window = tk.StringVar(value='10')
        self.port = tk.StringVar(value=port or '')
        self.status = tk.StringVar(value='OFFLINE • All signals 0 (OFF)')
        toolbar = ttk.Frame(root, padding=12)
        toolbar.pack(fill='x')
        ttk.Label(toolbar, text='TX16S  /  RECEIVER SCOPE', font=('Segoe UI', 15, 'bold')).pack(side='left', padx=(0, 25))
        self.ports = ttk.Combobox(toolbar, textvariable=self.port, width=12)
        self.ports.pack(side='left')
        ttk.Button(toolbar, text='Refresh ports', command=self.refresh_ports).pack(side='left', padx=5)
        ttk.Button(toolbar, text='Connect', command=self.connect).pack(side='left')
        ttk.Button(toolbar, text='Disconnect', command=self.disconnect).pack(side='left', padx=5)
        ttk.Label(toolbar, text='History (s)').pack(side='left', padx=(20, 5))
        ttk.Combobox(toolbar, textvariable=self.window, values=('5', '10', '20', '30'), state='readonly', width=4).pack(side='left')
        ttk.Button(toolbar, text='Clear', command=self.history.clear).pack(side='left', padx=5)
        tk.Label(root, textvariable=self.status, bg='#101827', fg='#71d8cb', anchor='w', padx=16, pady=10, font=('Segoe UI', 11)).pack(fill='x')
        self.canvas = tk.Canvas(root, bg='#101827', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        self.refresh_ports()
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.tick()
        if port:
            self.connect()

    def refresh_ports(self):
        try:
            from serial.tools import list_ports
            ports = [p.device for p in list_ports.comports()]
            self.ports['values'] = ports
        except ImportError:
            self.status.set('OFFLINE • All signals 0 • Install pyserial to connect')

    def disconnect(self):
        if self.stop:
            self.stop.set()
        self.stop = None
        self.last_rx = None
        self.link = False
        self.values = [0.0] * 16
        self.status.set('OFFLINE • All signals 0 (OFF)')

    def connect(self):
        self.disconnect()
        if not self.port.get():
            self.status.set('OFFLINE • Choose a Pico USB serial port, then Connect')
            return
        self.stop = threading.Event()
        threading.Thread(target=self.read_serial, args=(self.port.get(), self.stop), daemon=True).start()
        self.status.set('Waiting for receiver data • All signals 0')

    def read_serial(self, port, stop):
        def publish(item):
            try:
                self.events.put_nowait((stop, item))
            except queue.Full:
                pass
        try:
            import serial
            with serial.Serial(port, 115200, timeout=0.1) as connection:
                pending = b''
                while not stop.is_set():
                    pending += connection.read(connection.in_waiting or 1)
                    while b'\n' in pending:
                        line, pending = pending.split(b'\n', 1)
                        try:
                            result = parse_line(line.decode('utf-8', errors='replace').strip())
                            if result:
                                publish((time.monotonic(), result))
                        except (ValueError, KeyError, TypeError, SyntaxError):
                            pass
                    if len(pending) > 8192:
                        pending = b''
        except Exception as exc:
            publish(str(exc))

    def tick(self):
        now = time.monotonic()
        while True:
            try:
                source, item = self.events.get_nowait()
            except queue.Empty:
                break
            if source is not self.stop:
                continue
            if isinstance(item, str):
                self.disconnect()
                self.status.set('OFFLINE • All signals 0 • ' + item)
            else:
                self.last_rx, (self.values, self.link) = item
        if self.last_rx is not None:
            if now - self.last_rx > 0.5 or not self.link:
                self.values = [0.0] * 16
                self.status.set('NO ELRS DATA • All signals 0 (OFF)')
            else:
                self.status.set('LIVE • ' + self.port.get() + ' • Updated {:.0f} ms ago'.format((now - self.last_rx) * 1000))
        self.history.append((now, tuple(self.values)))
        self.draw(now)
        self.root.after(33, self.tick)

    def draw(self, now):
        c = self.canvas
        c.delete('all')
        width, height = max(c.winfo_width(), 700), max(c.winfo_height(), 500)
        duration = float(self.window.get())
        colors = ('#64d8ef', '#bda4ff', '#ffcf70', '#77e3ad')
        rows, cols = 8, 2
        samples = [(t, v) for t, v in self.history if now - t <= duration]
        for i in range(16):
            col, row = i // rows, i % rows
            x, y = col * width / cols + 4, row * height / rows + 3
            w, h = width / cols - 12, height / rows - 7
            color = colors[i % 4]
            c.create_rectangle(x, y, x+w, y+h, fill='#192438', outline='#2a3a50')
            value = self.values[i]
            state = 'OFF' if value < .25 else ('MID' if value < .75 else 'ON')
            label = 'CH{:02d}'.format(i+1) + ('  / Analog' if i < 4 else '  / Aux')
            c.create_text(x+10, y+15, text=label, anchor='w', fill='#e6edf8', font=('Segoe UI', 10, 'bold'))
            c.create_text(x+w-10, y+15, text=('{:3.0f}%'.format(value*100) if i < 4 else state + '  {:3.0f}%'.format(value*100)), anchor='e', fill=color, font=('Consolas', 11))
            left, right, top, bottom = x+30, x+w-15, y+32, y+h-17
            for fraction in (0, .5, 1):
                gy = bottom - fraction*(bottom-top)
                c.create_line(left, gy, right, gy, fill='#2a3a50')
            for fraction in (0, .25, .5, .75, 1):
                gx = left + fraction*(right-left)
                c.create_line(gx, top, gx, bottom, fill='#26354a')
            points = []
            for t, values in samples:
                px = right - (now-t)/duration*(right-left)
                py = bottom - values[i]*(bottom-top)
                if points:
                    points.extend((px, points[-1]))
                points.extend((px, py))
            if len(points) >= 4:
                c.create_line(*points, fill=color, width=2)
            c.create_text(left, bottom+9, text='−{} s'.format(int(duration)), anchor='w', fill='#92a2bc', font=('Segoe UI', 7))
            c.create_text(right, bottom+9, text='now', anchor='e', fill='#92a2bc', font=('Segoe UI', 7))

    def close(self):
        self.disconnect()
        self.root.destroy()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', help='Pico USB serial port, e.g. COM3')
    args = parser.parse_args()
    root = tk.Tk()
    Scope(root, args.port)
    root.mainloop()
