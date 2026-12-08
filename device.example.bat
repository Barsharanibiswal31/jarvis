@echo off
rem Copy this file to device.bat and replace YOUR_DEVICE_IP / ADB_PATH for Android ADB over Wi-Fi

set DEVICE_IP=YOUR_DEVICE_IP
set ADB_PORT=5555
set ADB_PATH=C:\platform-tools\adb.exe

%ADB_PATH% disconnect
%ADB_PATH% tcpip %ADB_PORT%
timeout 3
%ADB_PATH% connect %DEVICE_IP%:%ADB_PORT%
