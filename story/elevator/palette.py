"""Locked palette for ELEVATOR. Five colours, chosen from this story's world,
and nothing else. Skin is one warm tone for the whole cast."""

PAL = dict(
    cobalt="#2b3fa8",      # blue   -- cool room, every shadow
    skin="#f0705c",        # warm skin, the WHOLE cast
    cream="#f2e6c9",       # pale   -- lobby wall, daylight
    gold="#e0a22c",        # accent -- buttons, floor indicator, the box
    green="#2f6f4f",       # accent -- the lobby plant

    # derived from skin: one darker where something throws shade,
    # one lighter where fat or bone catches light. nothing else.
    skin_shade="#bf4440",
    skin_light="#ff9d86",

    # fixed by the style, not by the story
    lilac="#ded0ea",       # eye whites only
    tooth="#f2e6cf",
    gum="#b8474f",
    tongue="#d4606a",
    violet="#4a4b92",      # blue-violet shadow on cream
)
