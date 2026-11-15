#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-82 installer
#endif
#define AppVersion "82.0"
[Setup]
AppId={{81858282-8282-4082-8282-202611150082
AppName=只打庄81858-82
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-82
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-82
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer82
OutputBaseFilename=ZhiDaZhuang81858-B-82-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-82.exe
[Files]
Source: "{#BuildRoot}\dist82\ZhiDaZhuang81858-B-82\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-82"; Filename: "{app}\ZhiDaZhuang81858-B-82.exe"
Name: "{autoprograms}\只打庄81858-82"; Filename: "{app}\ZhiDaZhuang81858-B-82.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-82.exe"; Description: "启动只打庄81858-82"; Flags: postinstall nowait skipifsilent
