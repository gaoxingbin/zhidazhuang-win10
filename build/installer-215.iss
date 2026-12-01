#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-215 installer
#endif
#define AppVersion "215.0"
[Setup]
AppId={{81858215-0215-4215-8215-202620080215
AppName=只打庄81858-215
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-215
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-215
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer215
OutputBaseFilename=ZhiDaZhuang81858-B-215-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-215.exe
[Files]
Source: "{#BuildRoot}\dist215\ZhiDaZhuang81858-B-215\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-215"; Filename: "{app}\ZhiDaZhuang81858-B-215.exe"
Name: "{autoprograms}\只打庄81858-215"; Filename: "{app}\ZhiDaZhuang81858-B-215.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-215.exe"; Description: "启动只打庄81858-215"; Flags: postinstall nowait skipifsilent
