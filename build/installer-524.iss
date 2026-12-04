#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-524 installer
#endif
#define AppVersion "524.0"
[Setup]
AppId={{81858524-0524-4524-8524-202620080524
AppName=只打庄81858-524
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-524
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-524
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer524
OutputBaseFilename=ZhiDaZhuang81858-524-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-524.exe
[Files]
Source: "{#BuildRoot}\dist524\ZhiDaZhuang81858-524\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-524"; Filename: "{app}\ZhiDaZhuang81858-524.exe"
Name: "{autoprograms}\只打庄81858-524"; Filename: "{app}\ZhiDaZhuang81858-524.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-524.exe"; Description: "启动只打庄81858-524"; Flags: postinstall nowait skipifsilent
