#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-207 installer
#endif
#define AppVersion "207.0"
[Setup]
AppId={{81858207-0207-4207-8207-202620080207
AppName=只打庄81858-207
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-207
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-207
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer207
OutputBaseFilename=ZhiDaZhuang81858-B-207-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-207.exe
[Files]
Source: "{#BuildRoot}\dist207\ZhiDaZhuang81858-B-207\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-207"; Filename: "{app}\ZhiDaZhuang81858-B-207.exe"
Name: "{autoprograms}\只打庄81858-207"; Filename: "{app}\ZhiDaZhuang81858-B-207.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-207.exe"; Description: "启动只打庄81858-207"; Flags: postinstall nowait skipifsilent
