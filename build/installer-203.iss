#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-203 installer
#endif
#define AppVersion "203.0"
[Setup]
AppId={{81858203-0203-4203-8203-202620080203
AppName=只打庄81858-203
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-203
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-203
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer203
OutputBaseFilename=ZhiDaZhuang81858-B-203-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-203.exe
[Files]
Source: "{#BuildRoot}\dist203\ZhiDaZhuang81858-B-203\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-203"; Filename: "{app}\ZhiDaZhuang81858-B-203.exe"
Name: "{autoprograms}\只打庄81858-203"; Filename: "{app}\ZhiDaZhuang81858-B-203.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-203.exe"; Description: "启动只打庄81858-203"; Flags: postinstall nowait skipifsilent
