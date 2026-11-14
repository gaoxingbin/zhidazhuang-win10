#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-67 installer
#endif
#define AppVersion "67.0"
[Setup]
AppId={{81858067-6767-6767-8067-202611140067}
AppName=只打庄81858-67
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-67
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-67
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer67
OutputBaseFilename=ZhiDaZhuang81858-B-67-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-67.exe
[Files]
Source: "{#BuildRoot}\dist67\ZhiDaZhuang81858-B-67\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-67"; Filename: "{app}\ZhiDaZhuang81858-B-67.exe"
Name: "{autoprograms}\只打庄81858-67"; Filename: "{app}\ZhiDaZhuang81858-B-67.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-67.exe"; Description: "启动只打庄81858-67"; Flags: postinstall nowait skipifsilent
