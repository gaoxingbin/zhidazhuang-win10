#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-79 installer
#endif
#define AppVersion "79.0"
[Setup]
AppId={{81858079-7979-4079-8079-202611150080
AppName=只打闲81858-79
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-79
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-79
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer79
OutputBaseFilename=ZhiDaXian81858-P-79-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-79.exe
[Files]
Source: "{#BuildRoot}\dist79\ZhiDaXian81858-P-79\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-79"; Filename: "{app}\ZhiDaXian81858-P-79.exe"
Name: "{autoprograms}\只打闲81858-79"; Filename: "{app}\ZhiDaXian81858-P-79.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-79.exe"; Description: "启动只打闲81858-79"; Flags: postinstall nowait skipifsilent
