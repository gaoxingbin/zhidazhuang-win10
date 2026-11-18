#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-111 installer
#endif
#define AppVersion "111.0"
[Setup]
AppId={{81858111-0111-4111-8111-202611180111
AppName=只打庄81858-111
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-111
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-111
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer111
OutputBaseFilename=ZhiDaZhuang81858-B-111-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-111.exe
[Files]
Source: "{#BuildRoot}\dist111\ZhiDaZhuang81858-B-111\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-111"; Filename: "{app}\ZhiDaZhuang81858-B-111.exe"
Name: "{autoprograms}\只打庄81858-111"; Filename: "{app}\ZhiDaZhuang81858-B-111.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-111.exe"; Description: "启动只打庄81858-111"; Flags: postinstall nowait skipifsilent
