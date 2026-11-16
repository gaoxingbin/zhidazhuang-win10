#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-85 installer
#endif
#define AppVersion "85.0"
[Setup]
AppId={{81858585-8585-4085-8585-202611150085
AppName=只打庄81858-85
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-85
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-85
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer85
OutputBaseFilename=ZhiDaZhuang81858-B-85-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-85.exe
[Files]
Source: "{#BuildRoot}\dist85\ZhiDaZhuang81858-B-85\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-85"; Filename: "{app}\ZhiDaZhuang81858-B-85.exe"
Name: "{autoprograms}\只打庄81858-85"; Filename: "{app}\ZhiDaZhuang81858-B-85.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-85.exe"; Description: "启动只打庄81858-85"; Flags: postinstall nowait skipifsilent
