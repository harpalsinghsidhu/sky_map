import math, time
from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.core.window import Window 
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label 
from kivy.uix.widget import Widget
from orient import Orientation

LAT, LON = 30.3745, 75.5487 # Barnala, Punjab (change for other places)
R = math.radians
Window.clearcolor = (0, 0, 0, 1)

# orbital elements: N, dN, i, di, w, dw, a, e, de, M, dM, (per day), Schlyter
SUN = (0, 0, 0, 0, 282.9404, 4.70935e-5, 1, 0.016709, -1.151e-9, 356.0470, 0.9856002585)
MOON = (125.1228, -0.0529538083, 5.1454, 0, 318.0634, 0.1643573223, 60.2666, 0.0549, 0, 115.3654, 13.0649929509)
PLANETS = [
    ("Mercury", (48.3313, 3.24587e-5, 7.0047, 5e-8, 29.1241, 1.01444e-5, 0.387098, 0.205635, 5.59e-10, 168.6562, 4.0923344368), (.7, .7, .7), 5),
    ("Venus", (76.6799, 2.4659e-5, 3.3946, 2.75e-8, 54.891, 1.38374e-5, 0.72333, 0.006773, -1.302e-9, 48.0052, 1.6021302244), (1, .95, .8), 7),
    ("Mars", (49.5574, 2.11081e-5, 1.8497, -1.78e-8, 286.5016, 2.92961e-5, 1.523688, 0.093405, 2.516e-9, 18.6021, 0.5240207766), (1, .3, .2), 6),
    ("Jupiter", (100.4542, 2.76854e-5, 1.303, -1.557e-7, 273.8777, 1.64505e-5, 5.20256, 0.048498, 4.469e-9, 19.895, 0.0830853001), (1, .85, .6), 8),
    ("Saturn", (113.6634, 2.3898e-5, 2.4886, -1.081e-7, 339.3939, 2.97661e-5, 9.55475, 0.055546, -9.499e-9, 316.967, 0.0334442282), (.9, .8, .4), 7),
]


def orbit(el, d):
    N0, Nd, i0, id_, w0, wd, a, e0, ed, M0, Md = el
    N, i, w, e, M = R(N0 + Nd * d), R(i0 + id_ * d), R(w0 + wd * d), e0 + ed * d, R((M0 + Md * d) % 360)
    E = M + e * math.sin(M) * (1 + e * math.cos(M))
    for _ in range(5):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    xv, yv = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    r, u = math.hypot(xv, yv), math.atan2(yv, xv) + w
    return (r * (math.cos(N) * math.cos(u) - math.sin(N) * math.sin(u) * math.cos(i)),
            r * (math.sin(N) * math.cos(u) + math.cos(N) * math.sin(u) * math.cos(i)),
            r * math.sin(u) * math.sin(i))
            
            
def altaz(p, d, jd):
    ec, (x, y, z) = R(23.4393 - 3.563e-7 * d), p
    ye, ze = y * math.cos(ec) - z * math.sin(ec), y * math.sin(ec) + z * math.cos(ec)
    ra, dec = math.atan2(ye, x), math.atan2(ze, math.hypot(x, ye))
    ha = R(280.46061837 + 360.98564736629 * (jd - 2451545.0) + LON) - ra
    la = R(LAT)
    alt = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    az = math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(dec) * math.cos(la)) + math.pi
    return math.degrees(alt), math.degrees(az) % 360
    
    
def sky(jd):
    d = jd - 2451543.5
    sun, moon = orbit(SUN, d), orbit(MOON, d)
    objs = [("Sun", *altaz(sun, d, jd), (1, 1, .3), 10), ("Moon", *altaz(moon, d, jd), (.9, .9, .9), 9)]
    for name, el, col, size in PLANETS:
        h = orbit(el, d)
        objs.append((name, *altaz((h[0] + sun[0], h[1] + sun[1], h[2]), d, jd), col, size))
    cosel = sum(a * b for a, b in zip(sun, moon)) / (math.dist(sun, (0, 0, 0)) * math.dist(moon, (0, 0, 0)))
    return objs, (1 - cosel) / 2
    
    
def unit(alt, az):
    a, z = R(alt), R(az)
    return (math.cos(a) * math.sin(z), math.cos(a) * math.cos(z), math.sin(a))  # east, north, up
    
    
def dot(u, v):
    return sum(p * q for p, q in zip(u, v))
    
    
class SkyView(Widget):
    objs = []
    axes = None  # phone axes from sensors; None = all-sky chart
    off = 0.0 # azimuth calibration offset (degrees)
    
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(size=self.draw, pos=self.draw)
        
    def text(self, s, x, y, size=14):
        l = CoreLabel(text=s, font_size=size)
        l.refresh()
        t = l.texture
        Color(1, 1, 1)
        Rectangle(texture=t, pos=(x - t.width / 2, y - t.height / 2), size=t.size)
        
    def mark(self, x, y, name, col, size):
        Color(*col)
        Ellipse(pos=(x - size, y - size), size=(2 * size, 2 * size))
        self.text(name, x, y + size + 10, 12)
        
    def proj(self, alt, az):
        """Where a sky point lands on the screen (like nothing through the phone), or None."""
        right, top, fwd = self.axes
        s = unit(alt, az - self.off)
        f = dot(s, fwd)
        if f < 0.2:
            return None
        k = self.width / R(60) / f  # 60 degrees across the screen
        return self.center_x + k * dot(s, right), self.center_y + k * dot(s, top)
        
    def draw(self, *a):
        self.canvas.clear()
        with self.canvas:
            self.draw_ar() if self.axes else self.draw_disc()
            
    def draw_ar(self):
        cx, cy = self.center 
        Color(.3, .3, .5)
        for az in range(0, 360, 5):
            p = self.proj(0, az)
            if p:
                Ellipse(pos=(p[0] - 2, p[1] - 2), size=(4, 4))
        for s, az in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
            p = self.proj(0, az)
            if p:
                self.text(s, p[0], p[1] - 22, 18)
        for name, alt, az, col, size in self.objs:
            p = self.proj(alt, az)
            if p:
                self.mark(*p, name, col, size)
        Color(1, 0, 0)
        Line(points=[cx - 20, cy, cx + 20, cy], width=1)
        Line(points=[cx, cy - 20, cx, cy + 20], width=1)
        
    def draw_disc(self):
        cx, cy = self.center
        rad = min(self.size) / 2 - 28
        Color(.05, .07, .18)
        Ellipse(pos=(cx - rad, cy - rad), size=(2 * rad, 2 * rad))
        Color(.3, .3, .5)
        for f in (1, 2 / 3, 1 / 3):
            Line(circle=(cx, cy, rad * f), width=1)
        for s, az in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
            self.text(s, cx - (rad + 14) * math.sin(R(az)), cy + (rad + 14) * math.cos(R(az)), 16)
        for name, alt, az, col, size in self.objs:
            if alt >= 0:
                rho = rad * (90 - alt) / 90
                self.mark(cx - rho * math.sin(R(az)), cy + rho * math.cos(R(az)), name, col, size)
                
                
class SkyApp(App):
    def build(self):
        self.hours, self.sensing, self.ori, self.note = 0.0, False, None, ""
        root = BoxLayout(orientation="vertical")
        self.view = SkyView()
        self.info = Label(size_hint_y=None, height=215, font_size="14sp", halign="left", valign="top", padding=(12, 4))
        self.info.bind(size=lambda w, s: setattr(w, "text_size", s))
        bar = BoxLayout(size_hint_y=None, height=70)
        for t, dh in (("-1 day", -24), ("-1 h", -1), ("Now", None), ("+1 h", 1), ("+1 day", 24)):
            bar.add_widget(Button(text=t, on_release=lambda b, dh=dh: self.step(dh)))
        bar2 = BoxLayout(size_hint_y=None, height=70)
        bar2.add_widget(Button(text="Sensor view", on_release=self.toggle))
        bar2.add_widget(Button(text="Calibrate", on_release=self.calibrate))
        for w in (self.view, self.info, bar, bar2):
            root.add_widget(w)
        Clock.schedule_interval(lambda dt: self.refresh(), 30)
        Clock.schedule_interval(self.tick, 1 / 20)
        self.refresh()
        return root
        
    def on_stop(self):
        if self.ori:
            self.ori.stop()
            
    def step(self, dh):
        self.hours = 0.0 if dh is None else self.hours + dh
        self.refresh()
        
    def toggle(self, b):
        if not self.sensing:
            self.ori = self.ori or Orientation()
            if not self.ori.ok:
                self.note = "No motion sensors found"
                return self.refresh()
            self.note = "Point the back of the phone at the sky"
        else:
            self.view.axes, self.note = None, ""
        self.sensing = not self.sensing
        b.text = "Sky chart" if self.sensing else "Sensor view"
        self.refresh()
        
    def tick(self, dt):
        if self.sensing:
            self.view.axes = self.ori.read()
            self.view.draw()
            
    def calibrate(self, b):
        f = self.view.axes and self.view.axes[2]
        if not f:
            self.note = "Turn on Sensor view first"
        else: # snap compass to the Moon/planet nearest the red cross (never the Sun)
            near = lambda o: dot(unit(o[1], o[2] - self.view.off), f)
            best = max((o for o in self.view.objs if o[0] != "Sun" and o[1] > 0), key=near, default=None)
            if best and near(best) > math.cos(R(30)):
                self.view.off = best[2] - math.degrees(math.atan2(f[0], f[1]))
                self.note = "Calibrated on " + best[0]
            else:
                self.note = "Aim the red cross at the Moon or a planet, then tap Calibrate"
        self.refresh()
        
    def refresh(self):
        now = time.time() + self.hours * 3600
        objs, ill = sky(now / 86400 + 2440587.5)
        self.view.objs = objs
        self.view.draw()
        lines = [time.strftime("%a %d %b %H:%M", time.localtime(now)) + "   Moon lit: %d%%" % (ill * 100)]
        for n, alt, az, _, _ in objs:
            lines.append("%-8s alt %3d  az %3d %s" % (n, alt, az, "" if alt >= 0 else "(below horizon)"))
        if self.note:
            lines.append(self.note)
        self.info.text = "\n".join(lines)
        
        
SkyApp().run()
