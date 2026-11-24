{
  description = "ESP32-hijack probe: ESP32 CAN sniffer firmware + desktop CAN tools";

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

      # Separate interpreter for CAN scripts, so it never shadows ESP-IDF's own python.
      canpy-env = pkgs.python3.withPackages (ps: [
        ps.python-can
        ps.cantools
        ps.pyserial
      ]);
      canpy = pkgs.writeShellScriptBin "canpy" ''exec ${canpy-env}/bin/python "$@"'';

      esp-info = pkgs.writeShellScriptBin "esp-info" ''
        shopt -s nullglob
        for p in /dev/ttyUSB* /dev/ttyACM*; do
          echo "== $p"
          esptool.py --port "$p" flash_id 2>&1 \
            | grep -iE 'chip is|features|crystal|mac:|flash size' | sort -u
        done
      '';

      # SLCAN over USB serial -> SocketCAN interface. Needs root (creates a netdev).
      # Bitrate codes: s4 = 125 kbit/s (MS/MM-CAN), s6 = 500 kbit/s (HS-CAN).
      # Listen-only is enforced by the probe firmware, not by this script.
      can-up = pkgs.writeShellScriptBin "can-up" ''
        dev=''${1:-/dev/ttyUSB0}; speed=''${2:-s4}; iface=''${3:-slcan0}
        sudo ${pkgs.can-utils}/bin/slcand -o -c -"$speed" "$dev" "$iface"
        sudo ${pkgs.iproute2}/bin/ip link set "$iface" up
        echo "$iface up on $dev ($speed). Try: candump -ta $iface"
      '';
      can-down = pkgs.writeShellScriptBin "can-down" ''
        iface=''${1:-slcan0}
        sudo ${pkgs.iproute2}/bin/ip link set "$iface" down || true
        sudo ${pkgs.procps}/bin/pkill -f "slcand.*$iface" || true
      '';
    in
    {
      devShells.${system}.default = pkgs.mkShell {
        name = "esp32-hijack-probe";
        packages = [
          pkgs.esp-idf-xtensa # build/flash the probe firmware
          pkgs.tio
          pkgs.can-utils # candump, cansniffer, slcand, isotpdump
          pkgs.savvycan
          pkgs.socat # Wi-Fi bridge: socat pty,link=/tmp/ttyCAN,raw tcp:<esp-ip>:3333
          pkgs.iproute2
          canpy
          esp-info
          can-up
          can-down
        ];
        shellHook = ''
          echo "probe shell: ESP-IDF $(cat ${pkgs.esp-idf-xtensa}/version.txt 2>/dev/null)"
          echo "  esp-info | can-up [dev] [s4|s6] [iface] | candump -ta slcan0 | SavvyCAN | canpy script.py"
        '';
      };

      formatter.${system} = pkgs.nixfmt-rfc-style;
    };
}
