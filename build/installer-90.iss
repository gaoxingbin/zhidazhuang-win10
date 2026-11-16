#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-90 installer
#endif
#define AppVersion "90.0"
[Setup]
AppId={{81859090-9090-4090-9090-202611160090
AppName=只打庄81858-90
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-90
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-90
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer90
OutputBaseFilename=ZhiDaZhuang81858-B-90-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-90.exe
[Files]
Source: "{#BuildRoot}\dist90\ZhiDaZhuang81858-B-90\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-90"; Filename: "{app}\ZhiDaZhuang81858-B-90.exe"
Name: "{autoprograms}\只打庄81858-90"; Filename: "{app}\ZhiDaZhuang81858-B-90.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-90.exe"; Description: "启动只打庄81858-90"; Flags: postinstall nowait skipifsilent
