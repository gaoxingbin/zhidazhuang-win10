#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-91 installer
#endif
#define AppVersion "91.0"
[Setup]
AppId={{81859191-9191-4091-9191-202611160091
AppName=只打庄81858-91
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-91
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-91
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer91
OutputBaseFilename=ZhiDaZhuang81858-B-91-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-91.exe
[Files]
Source: "{#BuildRoot}\dist91\ZhiDaZhuang81858-B-91\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-91"; Filename: "{app}\ZhiDaZhuang81858-B-91.exe"
Name: "{autoprograms}\只打庄81858-91"; Filename: "{app}\ZhiDaZhuang81858-B-91.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-91.exe"; Description: "启动只打庄81858-91"; Flags: postinstall nowait skipifsilent
