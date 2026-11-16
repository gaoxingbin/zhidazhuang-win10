#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-87 installer
#endif
#define AppVersion "87.0"
[Setup]
AppId={{81858787-8787-4087-8787-202611160087
AppName=只打庄81858-87
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-87
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-87
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer87
OutputBaseFilename=ZhiDaZhuang81858-B-87-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-87.exe
[Files]
Source: "{#BuildRoot}\dist87\ZhiDaZhuang81858-B-87\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-87"; Filename: "{app}\ZhiDaZhuang81858-B-87.exe"
Name: "{autoprograms}\只打庄81858-87"; Filename: "{app}\ZhiDaZhuang81858-B-87.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-87.exe"; Description: "启动只打庄81858-87"; Flags: postinstall nowait skipifsilent
