#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-118 installer
#endif
#define AppVersion "118.0"
[Setup]
AppId={{81858118-0118-4118-8118-202611880118
AppName=只打庄81858-118
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-118
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-118
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer118
OutputBaseFilename=ZhiDaZhuang81858-B-118-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-118.exe
[Files]
Source: "{#BuildRoot}\dist118\ZhiDaZhuang81858-B-118\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-118"; Filename: "{app}\ZhiDaZhuang81858-B-118.exe"
Name: "{autoprograms}\只打庄81858-118"; Filename: "{app}\ZhiDaZhuang81858-B-118.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-118.exe"; Description: "启动只打庄81858-118"; Flags: postinstall nowait skipifsilent
