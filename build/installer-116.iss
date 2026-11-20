#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-116 installer
#endif
#define AppVersion "116.0"
[Setup]
AppId={{81858116-0116-4116-8116-202611680116
AppName=只打庄81858-116
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-116
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-116
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer116
OutputBaseFilename=ZhiDaZhuang81858-B-116-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-116.exe
[Files]
Source: "{#BuildRoot}\dist116\ZhiDaZhuang81858-B-116\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-116"; Filename: "{app}\ZhiDaZhuang81858-B-116.exe"
Name: "{autoprograms}\只打庄81858-116"; Filename: "{app}\ZhiDaZhuang81858-B-116.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-116.exe"; Description: "启动只打庄81858-116"; Flags: postinstall nowait skipifsilent
