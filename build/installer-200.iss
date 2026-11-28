#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-200 installer
#endif
#define AppVersion "200.0"
[Setup]
AppId={{81858200-0200-4200-8200-202620080200
AppName=只打庄81858-200
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-200
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-200
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer200
OutputBaseFilename=ZhiDaZhuang81858-B-200-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-200.exe
[Files]
Source: "{#BuildRoot}\dist200\ZhiDaZhuang81858-B-200\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-200"; Filename: "{app}\ZhiDaZhuang81858-B-200.exe"
Name: "{autoprograms}\只打庄81858-200"; Filename: "{app}\ZhiDaZhuang81858-B-200.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-200.exe"; Description: "启动只打庄81858-200"; Flags: postinstall nowait skipifsilent
