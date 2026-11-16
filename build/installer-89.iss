#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-89 installer
#endif
#define AppVersion "89.0"
[Setup]
AppId={{81858989-8989-4089-8989-202611160089
AppName=只打庄81858-89
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-89
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-89
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer89
OutputBaseFilename=ZhiDaZhuang81858-B-89-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-89.exe
[Files]
Source: "{#BuildRoot}\dist89\ZhiDaZhuang81858-B-89\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-89"; Filename: "{app}\ZhiDaZhuang81858-B-89.exe"
Name: "{autoprograms}\只打庄81858-89"; Filename: "{app}\ZhiDaZhuang81858-B-89.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-89.exe"; Description: "启动只打庄81858-89"; Flags: postinstall nowait skipifsilent
