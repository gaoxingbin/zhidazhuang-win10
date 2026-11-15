#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-73 installer
#endif
#define AppVersion "73.0"
[Setup]
AppId={{81858073-7373-4073-8073-202611140073}
AppName=只打庄81858-73
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-73
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-73
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer73
OutputBaseFilename=ZhiDaZhuang81858-B-73-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-73.exe
[Files]
Source: "{#BuildRoot}\dist73\ZhiDaZhuang81858-B-73\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-73"; Filename: "{app}\ZhiDaZhuang81858-B-73.exe"
Name: "{autoprograms}\只打庄81858-73"; Filename: "{app}\ZhiDaZhuang81858-B-73.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-73.exe"; Description: "启动只打庄81858-73"; Flags: postinstall nowait skipifsilent
