#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-110 installer
#endif
#define AppVersion "110.0"
[Setup]
AppId={{81858110-0110-4110-8110-202611180110
AppName=只打庄81858-110
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-110
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-110
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer110
OutputBaseFilename=ZhiDaZhuang81858-B-110-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-110.exe
[Files]
Source: "{#BuildRoot}\dist110\ZhiDaZhuang81858-B-110\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-110"; Filename: "{app}\ZhiDaZhuang81858-B-110.exe"
Name: "{autoprograms}\只打庄81858-110"; Filename: "{app}\ZhiDaZhuang81858-B-110.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-110.exe"; Description: "启动只打庄81858-110"; Flags: postinstall nowait skipifsilent
