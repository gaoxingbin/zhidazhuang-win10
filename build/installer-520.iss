#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-520 installer
#endif
#define AppVersion "520.0"
[Setup]
AppId={{81858520-0520-4520-8520-202620080520
AppName=只打庄81858-520
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-520
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-520
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer520
OutputBaseFilename=ZhiDaZhuang81858-520-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-520.exe
[Files]
Source: "{#BuildRoot}\dist520\ZhiDaZhuang81858-520\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-520"; Filename: "{app}\ZhiDaZhuang81858-520.exe"
Name: "{autoprograms}\只打庄81858-520"; Filename: "{app}\ZhiDaZhuang81858-520.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-520.exe"; Description: "启动只打庄81858-520"; Flags: postinstall nowait skipifsilent
