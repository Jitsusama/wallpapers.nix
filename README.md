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
`sources/moonlit-woods.py`: hillsides of spruce stepping back into mist under
a low moon, with one cabin window lit, in Osaka Jade's pigments. It's darker
than the city (a mean luminance of 0.033 against 0.049) and holds nothing
bright but the moon, so a window that lets it through stays readable. The
script needs Python with NumPy and Pillow, and the same numbers draw the same
picture:

```sh
python3 sources/moonlit-woods.py 3840 2160 landscapes/moonlit-woods-green.png
```

## Usage

This repository is consumed as a flake input by my system configurations.

```nix
inputs.wallpapers.url = "github:Jitsusama/wallpapers.nix";
```

[omarchy]: https://github.com/basecamp/omarchy
