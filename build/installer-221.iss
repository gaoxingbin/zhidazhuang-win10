#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-221 installer
#endif
#define AppVersion "221.0"
[Setup]
AppId={{81858221-0221-4221-8221-202620080221
AppName=只打庄81858-221
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-221
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-221
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer221
OutputBaseFilename=ZhiDaZhuang81858-B-221-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-221.exe
[Files]
Source: "{#BuildRoot}\dist221\ZhiDaZhuang81858-B-221\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-221"; Filename: "{app}\ZhiDaZhuang81858-B-221.exe"
Name: "{autoprograms}\只打庄81858-221"; Filename: "{app}\ZhiDaZhuang81858-B-221.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-221.exe"; Description: "启动只打庄81858-221"; Flags: postinstall nowait skipifsilent
