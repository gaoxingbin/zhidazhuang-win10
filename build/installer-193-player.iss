#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-193 installer
#endif
#define AppVersion "193.0"
[Setup]
AppId={{81858193-0193-4193-8193-202619390193
AppName=只打闲81858-193
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-193
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-193
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer193
OutputBaseFilename=ZhiDaXian81858-P-193-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-193.exe
[Files]
Source: "{#BuildRoot}\dist193\ZhiDaXian81858-P-193\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-193"; Filename: "{app}\ZhiDaXian81858-P-193.exe"
Name: "{autoprograms}\只打闲81858-193"; Filename: "{app}\ZhiDaXian81858-P-193.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-193.exe"; Description: "启动只打闲81858-193"; Flags: postinstall nowait skipifsilent
