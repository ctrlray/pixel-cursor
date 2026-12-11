# pixel-cursor

A pixel-art Xcursor theme that recolors itself. The cursor shapes are stored as
24x24 text templates; a theme is just a palette applied to them.

## Palette slots

| letter | slot   | role                         |
|--------|--------|------------------------------|
| `#`    | edge   | outer black outline                |
| `i`    | inside | fill                         |
| `H`    | light  | highlight (top-left edge)    |
| `M`    | main   | main outline (the accent)    |
| `S`    | shade  | shadow (bottom-right edge)   |
| `D`    | deep   | darkest tone (spinners only) |

`edge`, `inside`, `main` are required. `light`, `shade`, `deep` are derived from
`main` if you leave them out (hand-picking them is better for pastel accents).

## Use it from a NixOS flake

```nix
# flake.nix inputs
pixel-cursor.url = "git+https://codeberg.org/ctrlray/pixel-cursor";

# anywhere you have pkgs
cursorPkg = inputs.pixel-cursor.lib.mkCursor pkgs {
  name = "pixel-neon-nordic";   # must match home.pointerCursor.name
  palette = {
    edge = "#141923"; inside = "#dfe5f0";
    light = "#a9c1e8"; main = "#7aa2d4"; shade = "#6089bd"; deep = "#4b6a94";
  };
};
```

Pointer sizes are exact multiples of 24 (24, 48, 72, 96).

## Without Nix

    python3 tools/build.py --palette palettes/nordic.json --name pixel-neon-nordic --out out
    cp -r out/pixel-neon-nordic ~/.local/share/icons/

## Editing a cursor

`cursors/<name>.txt`: a `hotspot x y` line, a `delay` (ms), then one or more
`frame` blocks of 24 rows. `.` is transparent. Animated cursors (`wait`,
`progress`) have 8 frames. `aliases.txt` lists the symlink names (`alias target`).
