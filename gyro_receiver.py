# gyro_receiver.py
import socket
import threading
import re
import math

_num = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")

def _clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x

def _quat_to_roll_pitch_deg(x, y, z, w):
    # Standard quaternion to roll/pitch conversion
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    sinp = 2.0 * (w * y - z * x)
    if abs(sinp) >= 1.0:
        pitch = math.copysign(math.pi / 2.0, sinp)
    else:
        pitch = math.asin(sinp)

    return math.degrees(roll), math.degrees(pitch)

class PhoneControls:
    def __init__(
        self,
        port=5006, # Changed to 5006 per your initial log
        smoothing=0.88,
        deadzone_deg=2.0,
        roll_threshold_deg=8.0,
        pitch_threshold_deg=8.0,
        invert_roll=False,
        invert_pitch=False,
        debug=False,
    ):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Allow immediate reuse of the port if the script restarts
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("0.0.0.0", port))
        self.sock.settimeout(0.5)

        self.smoothing = float(smoothing)
        self.deadzone_deg = float(deadzone_deg)
        self.roll_th = float(roll_threshold_deg)
        self.pitch_th = float(pitch_threshold_deg)

        self.invert_roll = bool(invert_roll)
        self.invert_pitch = bool(invert_pitch)
        self.debug = bool(debug)

        self._running = True
        self._roll = 0.0
        self._pitch = 0.0

        # Initialized to None to handle the first-packet calibration
        self._base_roll: float | None = None
        self._base_pitch: float | None = None
        self._base_alpha = 0.98

        self.t = threading.Thread(target=self._listen, daemon=True)
        self.t.start()

    def recenter(self):
        """Call this to reset the baseline to the current phone orientation."""
        self._base_roll = None
        self._base_pitch = None

    def _parse_roll_pitch(self, msg: str):
        found = _num.findall(msg)
        if len(found) < 3:
            return None

        nums = [float(x) for x in found]

        def looks_like_quat(a, b, c, d):
            return (abs(a) <= 1.2 and abs(b) <= 1.2 and abs(c) <= 1.2 and abs(d) <= 1.2)

        # Case 1 & 2: Degrees (Time, R, P, Y or R, P, Y)
        if len(nums) >= 3:
            # If 4+ values, assume index 1,2 are R,P. If 3 values, index 0,1.
            idx_r, idx_p = (1, 2) if len(nums) >= 4 else (0, 1)
            r, p = nums[idx_r], nums[idx_p]
            # Heuristic: If it looks like degrees (not quats), return them
            if abs(r) > 1.2 or abs(p) > 1.2:
                return r, p

        # Case 3 & 4: Quaternions
        if len(nums) >= 5 and looks_like_quat(nums[1], nums[2], nums[3], nums[4]):
            return _quat_to_roll_pitch_deg(nums[1], nums[2], nums[3], nums[4])
        if len(nums) >= 4 and looks_like_quat(nums[0], nums[1], nums[2], nums[3]):
            return _quat_to_roll_pitch_deg(nums[0], nums[1], nums[2], nums[3])

        # Case 5: Rotation vector
        if len(nums) >= 3 and all(abs(x) <= 1.2 for x in nums[:3]):
            x, y, z = nums[0], nums[1], nums[2]
            ww = 1.0 - (x*x + y*y + z*z)
            w = math.sqrt(ww) if ww > 0 else 0.0
            return _quat_to_roll_pitch_deg(x, y, z, w)

        return None

    def _listen(self):
        try:
            while self._running:
                try:
                    data, _ = self.sock.recvfrom(4096)
                    msg = data.decode("utf-8", errors="ignore").strip()

                    rp = self._parse_roll_pitch(msg)
                    if rp is None:
                        continue

                    raw_roll, raw_pitch = rp

                    if self.invert_roll: raw_roll = -raw_roll
                    if self.invert_pitch: raw_pitch = -raw_pitch

                    # --- FIXED BASELINE CALIBRATION ---
                    # Logic: If None, initialize. If float, smooth.
                    if self._base_roll is None or self._base_pitch is None:
                        self._base_roll = raw_roll
                        self._base_pitch = raw_pitch
                    else:
                        # Smooth the baseline to account for slow drift
                        self._base_roll = (self._base_alpha * self._base_roll) + ((1 - self._base_alpha) * raw_roll)
                        self._base_pitch = (self._base_alpha * self._base_pitch) + ((1 - self._base_alpha) * raw_pitch)

                    # Subtract baseline to get relative movement
                    adj_roll = raw_roll - self._base_roll
                    adj_pitch = raw_pitch - self._base_pitch

                    # Deadzone
                    if abs(adj_roll) < self.deadzone_deg: adj_roll = 0.0
                    if abs(adj_pitch) < self.deadzone_deg: adj_pitch = 0.0

                    # Final Smoothing for the output values
                    self._roll = (self.smoothing * self._roll) + ((1 - self.smoothing) * adj_roll)
                    self._pitch = (self.smoothing * self._pitch) + ((1 - self.smoothing) * adj_pitch)

                    if self.debug:
                        print(f"R:{self._roll:+.1f} P:{self._pitch:+.1f}")

                except socket.timeout:
                    continue
                except Exception as e:
                    if self.debug: print(f"Socket error: {e}")
        finally:
            self.sock.close()

    def get_buttons(self):
        left = self._roll <= -self.roll_th
        right = self._roll >= self.roll_th
        up = self._pitch <= -self.pitch_th
        down = self._pitch >= self.pitch_th
        return left, right, up, down

    def close(self):
        self._running = False