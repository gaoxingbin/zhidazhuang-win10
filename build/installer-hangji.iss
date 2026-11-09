#ifndef BuildRoot
  #error BuildRoot is required for this separate HangJiDa installer
#endif
#define AppVersion "59.1"
[Setup]
AppId={{81858160-1111-4444-8888-202611090001}
AppName=挂机打
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-HangJiDa
UsePreviousAppDir=no
DefaultGroupName=挂机打
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer-hangji
OutputBaseFilename=ZhiDaXian81858-HangJiDa-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-HangJiDa.exe
[Files]
Source: "{#BuildRoot}\dist-hangji\ZhiDaXian81858-HangJiDa\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\挂机打"; Filename: "{app}\ZhiDaXian81858-HangJiDa.exe"
Name: "{autoprograms}\挂机打"; Filename: "{app}\ZhiDaXian81858-HangJiDa.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-HangJiDa.exe"; Description: "启动挂机打"; Flags: postinstall nowait skipifsilent
; Installation and SQLite profile are different from 只打闲81858-59.
; No real user database is bundled, copied or overwritten.
