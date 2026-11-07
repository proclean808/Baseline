#!/data/data/com.termux/files/usr/bin/bash
getprop ro.product.model
ssh -V
SSH_AUTH_SOCK="$HOME/.ssh/platformula-agent.sock" ssh-add -l
adb devices -l
