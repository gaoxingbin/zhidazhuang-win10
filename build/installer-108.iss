#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-108 installer
#endif
#define AppVersion "108.0"
[Setup]
AppId={{81858108-0108-4108-8108-202611170108
AppName=只打庄81858-108
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-108
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-108
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer108
OutputBaseFilename=ZhiDaZhuang81858-B-108-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-108.exe
[Files]
Source: "{#BuildRoot}\dist108\ZhiDaZhuang81858-B-108\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-108"; Filename: "{app}\ZhiDaZhuang81858-B-108.exe"
Name: "{autoprograms}\只打庄81858-108"; Filename: "{app}\ZhiDaZhuang81858-B-108.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-108.exe"; Description: "启动只打庄81858-108"; Flags: postinstall nowait skipifsilent
