import math

try:
    from plyer import accelerometer, compass 
except Exception:  # plyer missing
    accelerometer = compass = None
    
    
def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1
    return [c / n for c in v]
    
    
def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    
    
class Orientation:
    """Phone orientation from accelerometer + magnetometer (low-pass smoothed)."""
    
    def __init__(self):
        self.acc = self.mag = None
        self.ok = False
        try:
            accelerometer.enable()
            compass.enable()
            self.ok = True
        except Exception:
            pass 
            
    def _mix(self, old, new):
        if not new or None in new:
            return old
        return list(new) if old is None else [o + 0.15 * (n - o) for o, n in zip(old, new)]
        
    def read(self):
        """Return (right, top, forward): phone axes in (east, north, up) coords, or None.
        forward = the direction the back of the phone points."""
        if not self.ok:
            return None
        try:
            self.acc = self._mix(self.acc, accelerometer.acceleration)
            self.mag = self._mix(self.mag, compass.field)
        except Exception:
            return None
        if self.acc is None or self.mag is None:
            return None
        up = _norm(self.acc)
        east = _norm(_cross(self.mag, up))
        north = _cross(up, east)
        return ((east[0], north[0], up[0]),
                (east[1], north[1], up[1]),
                (-east[2], -north[2], -up[2]))
    
    def stop(self):
        try:
            accelerometer.disable()
            compass.disable()
        except Exception:
            pass 
            
