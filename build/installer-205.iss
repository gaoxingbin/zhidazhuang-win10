#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-205 installer
#endif
#define AppVersion "205.0"
[Setup]
AppId={{81858205-0205-4205-8205-202620080205
AppName=只打庄81858-205
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-205
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-205
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer205
OutputBaseFilename=ZhiDaZhuang81858-B-205-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-205.exe
[Files]
Source: "{#BuildRoot}\dist205\ZhiDaZhuang81858-B-205\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-205"; Filename: "{app}\ZhiDaZhuang81858-B-205.exe"
Name: "{autoprograms}\只打庄81858-205"; Filename: "{app}\ZhiDaZhuang81858-B-205.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-205.exe"; Description: "启动只打庄81858-205"; Flags: postinstall nowait skipifsilent
