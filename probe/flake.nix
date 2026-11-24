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

      # SLCAN over USB serial -> SocketCAN interface, for live viewing. Needs root (creates a netdev).
      # Always 125 kbit/s (s4, MS/MM-CAN; the sniffer refuses any other bitrate) and listen-only open
      # ('L'; the sniffer is listen-only in firmware and hardware regardless). Serial 460800 baud.
      # Recordings: use tools/capture.py instead; it recovers lines the serial link garbles, the kernel drops them.
      can-up = pkgs.writeShellScriptBin "can-up" ''
        dev=''${1:-/dev/ttyUSB0}; iface=''${2:-slcan0}
        sudo ${pkgs.can-utils}/bin/slcand -l -c -s4 -S 460800 "$dev" "$iface"
        sudo ${pkgs.iproute2}/bin/ip link set "$iface" up
        echo "$iface up on $dev (125 kbit/s, listen-only). Try: candump -ta $iface"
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
          echo "  esp-info | canpy tools/capture.py --port DEV --label NAME | can-up [dev] [iface] + candump -ta slcan0 | SavvyCAN"
        '';
      };

      formatter.${system} = pkgs.nixfmt-rfc-style;
    };
}
