#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-112 installer
#endif
#define AppVersion "112.0"
[Setup]
AppId={{81858112-0112-4112-8112-202611280112
AppName=只打庄81858-112
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-112
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-112
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer112
OutputBaseFilename=ZhiDaZhuang81858-B-112-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-112.exe
[Files]
Source: "{#BuildRoot}\dist112\ZhiDaZhuang81858-B-112\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-112"; Filename: "{app}\ZhiDaZhuang81858-B-112.exe"
Name: "{autoprograms}\只打庄81858-112"; Filename: "{app}\ZhiDaZhuang81858-B-112.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-112.exe"; Description: "启动只打庄81858-112"; Flags: postinstall nowait skipifsilent
