#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-215 installer
#endif
#define AppVersion "215.0"
[Setup]
AppId={{81858215-0215-4215-8215-202621590215
AppName=只打闲81858-215
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-215
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-215
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer215
OutputBaseFilename=ZhiDaXian81858-P-215-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-215.exe
[Files]
Source: "{#BuildRoot}\dist215\ZhiDaXian81858-P-215\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-215"; Filename: "{app}\ZhiDaXian81858-P-215.exe"
Name: "{autoprograms}\只打闲81858-215"; Filename: "{app}\ZhiDaXian81858-P-215.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-215.exe"; Description: "启动只打闲81858-215"; Flags: postinstall nowait skipifsilent
