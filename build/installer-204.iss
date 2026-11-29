#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-204 installer
#endif
#define AppVersion "204.0"
[Setup]
AppId={{81858204-0204-4204-8204-202620080204
AppName=只打庄81858-204
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-204
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-204
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer204
OutputBaseFilename=ZhiDaZhuang81858-B-204-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-204.exe
[Files]
Source: "{#BuildRoot}\dist204\ZhiDaZhuang81858-B-204\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-204"; Filename: "{app}\ZhiDaZhuang81858-B-204.exe"
Name: "{autoprograms}\只打庄81858-204"; Filename: "{app}\ZhiDaZhuang81858-B-204.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-204.exe"; Description: "启动只打庄81858-204"; Flags: postinstall nowait skipifsilent
