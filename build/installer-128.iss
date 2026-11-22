#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-128 installer
#endif
#define AppVersion "128.0"
[Setup]
AppId={{81858128-0128-4128-8128-202612880128
AppName=只打庄81858-128
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-128
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-128
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer128
OutputBaseFilename=ZhiDaZhuang81858-B-128-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-128.exe
[Files]
Source: "{#BuildRoot}\dist128\ZhiDaZhuang81858-B-128\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-128"; Filename: "{app}\ZhiDaZhuang81858-B-128.exe"
Name: "{autoprograms}\只打庄81858-128"; Filename: "{app}\ZhiDaZhuang81858-B-128.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-128.exe"; Description: "启动只打庄81858-128"; Flags: postinstall nowait skipifsilent
