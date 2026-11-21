#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-119 installer
#endif
#define AppVersion "119.0"
[Setup]
AppId={{81858119-0119-4119-8119-202611980119
AppName=只打庄81858-119
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-119
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-119
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer119
OutputBaseFilename=ZhiDaZhuang81858-B-119-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-119.exe
[Files]
Source: "{#BuildRoot}\dist119\ZhiDaZhuang81858-B-119\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-119"; Filename: "{app}\ZhiDaZhuang81858-B-119.exe"
Name: "{autoprograms}\只打庄81858-119"; Filename: "{app}\ZhiDaZhuang81858-B-119.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-119.exe"; Description: "启动只打庄81858-119"; Flags: postinstall nowait skipifsilent
