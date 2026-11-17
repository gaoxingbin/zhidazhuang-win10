#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-97 installer
#endif
#define AppVersion "97.0"
[Setup]
AppId={{81859797-9797-4097-9797-202611170097
AppName=只打庄81858-97
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-97
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-97
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer97
OutputBaseFilename=ZhiDaZhuang81858-B-97-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-97.exe
[Files]
Source: "{#BuildRoot}\dist97\ZhiDaZhuang81858-B-97\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-97"; Filename: "{app}\ZhiDaZhuang81858-B-97.exe"
Name: "{autoprograms}\只打庄81858-97"; Filename: "{app}\ZhiDaZhuang81858-B-97.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-97.exe"; Description: "启动只打庄81858-97"; Flags: postinstall nowait skipifsilent
