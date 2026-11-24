#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-149 installer
#endif
#define AppVersion "149.0"
[Setup]
AppId={{81858149-0149-4149-8149-202614980149
AppName=只打庄81858-149
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-149
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-149
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer149
OutputBaseFilename=ZhiDaZhuang81858-B-149-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-149.exe
[Files]
Source: "{#BuildRoot}\dist149\ZhiDaZhuang81858-B-149\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-149"; Filename: "{app}\ZhiDaZhuang81858-B-149.exe"
Name: "{autoprograms}\只打庄81858-149"; Filename: "{app}\ZhiDaZhuang81858-B-149.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-149.exe"; Description: "启动只打庄81858-149"; Flags: postinstall nowait skipifsilent
