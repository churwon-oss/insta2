"""Locked palette for ELEVATOR, measured off the reference frames.

Sampled at pixel level: lit skin #ba84a2 (dusty mauve-pink, not salmon), its
shade #b26e6e (warmer and redder, not cooler), ink #220c1e (plum-black, not
sepia), mouth interior #ab4c38. The blues in the reference backgrounds sit
around #183048-#303060, so the cobalt came down to match.
"""

PAL = dict(
    cobalt="#2b3a6b",      # blue   -- cool room, every shadow
    skin="#ba84a2",        # dusty mauve-pink, the WHOLE cast
    cream="#e8dcc0",       # pale   -- lobby wall, daylight
    gold="#d8a43c",        # accent -- buttons, floor indicator, the box
    green="#3d6b52",       # accent -- the lobby plant

    skin_shade="#b26e6e",  # warmer and redder where something throws shade
    skin_light="#d3a3ba",  # paler where fat or bone catches light

    lilac="#dfe4ea",       # eye whites only
    tooth="#d8c07a",       # gold-ivory, like the reference
    tooth_deep="#a8873f",
    gum="#8f4038",
    tongue="#ab4c38",
    mouth_dark="#3a140f",
    violet="#3b3560",      # blue-violet shadow on cream
)
