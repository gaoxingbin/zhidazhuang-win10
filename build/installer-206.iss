#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-206 installer
#endif
#define AppVersion "206.0"
[Setup]
AppId={{81858206-0206-4206-8206-202620080206
AppName=只打庄81858-206
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-206
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-206
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer206
OutputBaseFilename=ZhiDaZhuang81858-B-206-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-206.exe
[Files]
Source: "{#BuildRoot}\dist206\ZhiDaZhuang81858-B-206\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-206"; Filename: "{app}\ZhiDaZhuang81858-B-206.exe"
Name: "{autoprograms}\只打庄81858-206"; Filename: "{app}\ZhiDaZhuang81858-B-206.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-206.exe"; Description: "启动只打庄81858-206"; Flags: postinstall nowait skipifsilent
