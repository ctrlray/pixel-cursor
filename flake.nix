{
  description = "Recolorable pixel-art Xcursor theme";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = f:
        nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
      mkCursorFor = pkgs:
        import ./mk-cursor.nix { inherit (pkgs) lib stdenvNoCC python3; };
      palette = file: builtins.fromJSON (builtins.readFile file);
    in
    {
      # use from another flake:  inputs.pixel-cursor.lib.mkCursor pkgs { name = ...; palette = {...}; }
      lib.mkCursor = mkCursorFor;

      packages = forAllSystems (pkgs: rec {
        ultraviolet = mkCursorFor pkgs {
          name = "pixel-neon-ultraviolet";
          palette = palette ./palettes/ultraviolet.json;
        };
        nordic = mkCursorFor pkgs {
          name = "pixel-neon-nordic";
          palette = palette ./palettes/nordic.json;
        };
        default = ultraviolet;
      });
    };
}
