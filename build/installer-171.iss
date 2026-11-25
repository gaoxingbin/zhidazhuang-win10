#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-171 installer
#endif
#define AppVersion "171.0"
[Setup]
AppId={{81858171-0171-4171-8171-202617180171
AppName=只打庄81858-171
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-171
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-171
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer171
OutputBaseFilename=ZhiDaZhuang81858-B-171-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-171.exe
[Files]
Source: "{#BuildRoot}\dist171\ZhiDaZhuang81858-B-171\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-171"; Filename: "{app}\ZhiDaZhuang81858-B-171.exe"
Name: "{autoprograms}\只打庄81858-171"; Filename: "{app}\ZhiDaZhuang81858-B-171.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-171.exe"; Description: "启动只打庄81858-171"; Flags: postinstall nowait skipifsilent
