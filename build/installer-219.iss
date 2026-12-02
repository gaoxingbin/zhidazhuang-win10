#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-219 installer
#endif
#define AppVersion "219.0"
[Setup]
AppId={{81858219-0219-4219-8219-202620080219
AppName=只打庄81858-219
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-219
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-219
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer219
OutputBaseFilename=ZhiDaZhuang81858-B-219-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-219.exe
[Files]
Source: "{#BuildRoot}\dist219\ZhiDaZhuang81858-B-219\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-219"; Filename: "{app}\ZhiDaZhuang81858-B-219.exe"
Name: "{autoprograms}\只打庄81858-219"; Filename: "{app}\ZhiDaZhuang81858-B-219.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-219.exe"; Description: "启动只打庄81858-219"; Flags: postinstall nowait skipifsilent
