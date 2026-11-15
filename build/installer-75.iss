#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-75 installer
#endif
#define AppVersion "75.0"
[Setup]
AppId={{81858075-7575-4075-8075-202611150075}
AppName=只打庄81858-75
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-75
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-75
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer75
OutputBaseFilename=ZhiDaZhuang81858-B-75-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-75.exe
[Files]
Source: "{#BuildRoot}\dist75\ZhiDaZhuang81858-B-75\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-75"; Filename: "{app}\ZhiDaZhuang81858-B-75.exe"
Name: "{autoprograms}\只打庄81858-75"; Filename: "{app}\ZhiDaZhuang81858-B-75.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-75.exe"; Description: "启动只打庄81858-75"; Flags: postinstall nowait skipifsilent
