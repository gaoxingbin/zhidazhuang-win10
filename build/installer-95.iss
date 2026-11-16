#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-95 installer
#endif
#define AppVersion "95.0"
[Setup]
AppId={{81859595-9595-4095-9595-202611160095
AppName=只打庄81858-95
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-95
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-95
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer95
OutputBaseFilename=ZhiDaZhuang81858-B-95-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-95.exe
[Files]
Source: "{#BuildRoot}\dist95\ZhiDaZhuang81858-B-95\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-95"; Filename: "{app}\ZhiDaZhuang81858-B-95.exe"
Name: "{autoprograms}\只打庄81858-95"; Filename: "{app}\ZhiDaZhuang81858-B-95.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-95.exe"; Description: "启动只打庄81858-95"; Flags: postinstall nowait skipifsilent
