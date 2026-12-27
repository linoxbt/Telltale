"""Lab pressure: use and free 350 MB, then read every file in /usr, so freed memory gets reused."""

import os

blocks = [bytearray(os.urandom(1 << 20)) for _ in range(350)]
del blocks
for folder, _, names in os.walk("/usr"):
    for name in names:
        try:
            with open(os.path.join(folder, name), "rb") as handle:
                handle.read()
        except OSError:
            pass
