{ pkgs ? import <nixpkgs> {} }:
  pkgs.mkShell {
    # nativeBuildInputs is usually what you want -- tools you need to run
    nativeBuildInputs = with pkgs.buildPackages; [ 
		python314
		python314Packages.flask
		python314Packages.scapy
		python314Packages.bokeh
		python314Packages.apscheduler
		python314Packages.mariadb
		mariadb
		#zlib
		#pkgs.stdenv.cc.cc.lib
		#pkgs.libGL
    ];
	#shellHook = ''
    #    export LD_LIBRARY_PATH="${pkgs.zlib}/lib/:${pkgs.stdenv.cc.cc.lib}/lib/:${pkgs.libGL}/lib/"
	#'';
}

