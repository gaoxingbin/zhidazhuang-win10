#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-211 installer
#endif
#define AppVersion "211.0"
[Setup]
AppId={{81858211-0211-4211-8211-202620080211
AppName=只打庄81858-211
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-211
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-211
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer211
OutputBaseFilename=ZhiDaZhuang81858-B-211-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-211.exe
[Files]
Source: "{#BuildRoot}\dist211\ZhiDaZhuang81858-B-211\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-211"; Filename: "{app}\ZhiDaZhuang81858-B-211.exe"
Name: "{autoprograms}\只打庄81858-211"; Filename: "{app}\ZhiDaZhuang81858-B-211.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-211.exe"; Description: "启动只打庄81858-211"; Flags: postinstall nowait skipifsilent
