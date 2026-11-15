#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-78 installer
#endif
#define AppVersion "78.0"
[Setup]
AppId={{81858078-7878-4078-8078-202611150079
AppName=只打闲81858-78
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-78
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-78
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer78
OutputBaseFilename=ZhiDaXian81858-P-78-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-78.exe
[Files]
Source: "{#BuildRoot}\dist78\ZhiDaXian81858-P-78\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-78"; Filename: "{app}\ZhiDaXian81858-P-78.exe"
Name: "{autoprograms}\只打闲81858-78"; Filename: "{app}\ZhiDaXian81858-P-78.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-78.exe"; Description: "启动只打闲81858-78"; Flags: postinstall nowait skipifsilent
