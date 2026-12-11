# mkCursor { name, palette } -> derivation installing share/icons/<name>
#
# palette slots (hex strings, "#" optional):
#   required: edge, inside, main
#   optional: light, shade, deep  (derived from `main` when omitted)
{ lib, stdenvNoCC, python3 }:

{ name, palette }:

let
  paletteFile = builtins.toFile "${name}-palette.json" (builtins.toJSON palette);
in
stdenvNoCC.mkDerivation {
  pname = name;
  version = "1.0";

  src = ./.;

  nativeBuildInputs = [ python3 ];
  dontConfigure = true;

  buildPhase = ''
    runHook preBuild
    python3 tools/build.py \
      --palette ${paletteFile} \
      --name ${lib.escapeShellArg name} \
      --out build
    runHook postBuild
  '';

  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/icons
    cp -a build/${lib.escapeShellArg name} $out/share/icons/
    runHook postInstall
  '';

  meta = {
    description = "Recolorable pixel-art Xcursor theme (${name})";
    license = lib.licenses.gpl3Plus;
    platforms = lib.platforms.linux;
  };
}
