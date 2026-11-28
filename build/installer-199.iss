#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-199 installer
#endif
#define AppVersion "199.0"
[Setup]
AppId={{81858199-0199-4199-8199-202619980199
AppName=只打庄81858-199
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-199
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-199
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer199
OutputBaseFilename=ZhiDaZhuang81858-B-199-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-199.exe
[Files]
Source: "{#BuildRoot}\dist199\ZhiDaZhuang81858-B-199\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-199"; Filename: "{app}\ZhiDaZhuang81858-B-199.exe"
Name: "{autoprograms}\只打庄81858-199"; Filename: "{app}\ZhiDaZhuang81858-B-199.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-199.exe"; Description: "启动只打庄81858-199"; Flags: postinstall nowait skipifsilent
