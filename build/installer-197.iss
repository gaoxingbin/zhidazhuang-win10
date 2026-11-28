#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-197 installer
#endif
#define AppVersion "197.0"
[Setup]
AppId={{81858197-0197-4197-8197-202619780197
AppName=只打庄81858-197
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-197
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-197
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer197
OutputBaseFilename=ZhiDaZhuang81858-B-197-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-197.exe
[Files]
Source: "{#BuildRoot}\dist197\ZhiDaZhuang81858-B-197\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-197"; Filename: "{app}\ZhiDaZhuang81858-B-197.exe"
Name: "{autoprograms}\只打庄81858-197"; Filename: "{app}\ZhiDaZhuang81858-B-197.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-197.exe"; Description: "启动只打庄81858-197"; Flags: postinstall nowait skipifsilent
