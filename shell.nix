{ pkgs ? import <nixpkgs> {} }:
  pkgs.mkShell {
    # nativeBuildInputs is usually what you want -- tools you need to run
    nativeBuildInputs = with pkgs.buildPackages; [ 
		python313Packages.flask
		python313Packages.scapy
		python313Packages.matplotlib
    ];
}

