#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-74 installer
#endif
#define AppVersion "74.0"
[Setup]
AppId={{81858074-7474-4074-8074-202611150074}
AppName=只打庄81858-74
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-74
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-74
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer74
OutputBaseFilename=ZhiDaZhuang81858-B-74-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-74.exe
[Files]
Source: "{#BuildRoot}\dist74\ZhiDaZhuang81858-B-74\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-74"; Filename: "{app}\ZhiDaZhuang81858-B-74.exe"
Name: "{autoprograms}\只打庄81858-74"; Filename: "{app}\ZhiDaZhuang81858-B-74.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-74.exe"; Description: "启动只打庄81858-74"; Flags: postinstall nowait skipifsilent
