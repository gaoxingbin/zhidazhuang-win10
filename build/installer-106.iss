#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-106 installer
#endif
#define AppVersion "106.0"
[Setup]
AppId={{81858106-0106-4106-8106-202611170106
AppName=只打庄81858-106
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-106
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-106
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer106
OutputBaseFilename=ZhiDaZhuang81858-B-106-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-106.exe
[Files]
Source: "{#BuildRoot}\dist106\ZhiDaZhuang81858-B-106\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-106"; Filename: "{app}\ZhiDaZhuang81858-B-106.exe"
Name: "{autoprograms}\只打庄81858-106"; Filename: "{app}\ZhiDaZhuang81858-B-106.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-106.exe"; Description: "启动只打庄81858-106"; Flags: postinstall nowait skipifsilent
