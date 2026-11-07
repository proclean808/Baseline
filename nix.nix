{ pkgs, ... }: { environment.packages = with pkgs; [ git openssh gnupg tmux python3 ]; }
