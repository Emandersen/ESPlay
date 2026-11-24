{
  description = "ESP32-hijack firmware: the replacement radio (ESP-IDF)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.11";
    esp-dev = {
      url = "github:mirrexagon/nixpkgs-esp-dev";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    { nixpkgs, esp-dev, ... }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs {
        inherit system;
        overlays = [ esp-dev.overlays.default ];
        # esptool still needs ecdsa, which nixpkgs marks insecure (nixpkgs-esp-dev issue #109).
        config.permittedInsecurePackages = [ "python3.13-ecdsa-0.19.1" ];
      };

      # List every connected ESP board: chip, revision, features, MAC, flash size.
      esp-info = pkgs.writeShellScriptBin "esp-info" ''
        shopt -s nullglob
        for p in /dev/ttyUSB* /dev/ttyACM*; do
          echo "== $p"
          esptool.py --port "$p" flash_id 2>&1 \
            | grep -iE 'chip is|features|crystal|mac:|flash size' | sort -u
        done
      '';
    in
    {
      devShells.${system}.default = pkgs.mkShell {
        name = "esp32-hijack-firmware";
        # xtensa toolchain covers ESP32 (owned boards) and ESP32-S3 (possible later upgrade).
        packages = [
          pkgs.esp-idf-xtensa
          pkgs.tio
          pkgs.clang-tools
          esp-info
        ];
        shellHook = ''
          echo "firmware shell: ESP-IDF $(cat ${pkgs.esp-idf-xtensa}/version.txt 2>/dev/null)"
          echo "  idf.py set-target esp32 | idf.py build | idf.py -p /dev/ttyUSB0 flash monitor | esp-info"
        '';
      };

      formatter.${system} = pkgs.nixfmt-rfc-style;
    };
}
