# wallpapers.nix

Personal wallpaper collection for Nix configurations.

## Structure

- `tiles/`: patterns that repeat without a seam.
- `landscapes/`: paintings drawn once, filling the screen.
- `sources/`: the scripts that draw the landscapes made here.

## Sources

`landscapes/glowing-city-green.png` and `landscapes/mountain-woods-green.png`
are Omarchy's Osaka Jade backgrounds ([basecamp/omarchy][omarchy], MIT
licence, copyright David Heinemeier Hansson), taken from
`themes/osaka-jade/backgrounds` at `77bfaca` and converted from WebP to PNG,
since Qt reads PNG without an extra plugin. The mountains were brought down
from 7680 by 4320 to 3840 by 2160.

`landscapes/moonlit-woods-green.png` is drawn here, by
`sources/moonlit-woods.py`: tall spruce near at hand, hillsides of it
stepping back into mist under the moon, and a cabin in a glade with its
window lit, in Osaka Jade's pigments. It's darker than the city (a mean
luminance of 0.030 against 0.049) and holds nothing bright but the moon and
the cabin's window: no pixel is lighter than `#dcc58a` or darker than
`#090f0d` in red, green or blue, which core.nix's theme states and holds a
terminal's words to, so a window that lets it through stays readable. Its
top is night, drawn down from the moon's glow, for the small things the
desktop draws there. The script needs Python with NumPy and Pillow, and the
same numbers draw the same picture:

```sh
python3 sources/moonlit-woods.py 3840 2160 landscapes/moonlit-woods-green.png
```

## Usage

This repository is consumed as a flake input by my system configurations.

```nix
inputs.wallpapers.url = "github:Jitsusama/wallpapers.nix";
```

[omarchy]: https://github.com/basecamp/omarchy
