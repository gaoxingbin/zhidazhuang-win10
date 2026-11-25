#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-174 installer
#endif
#define AppVersion "174.0"
[Setup]
AppId={{81858174-0174-4174-8174-202617480174
AppName=只打庄81858-174
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-174
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-174
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer174
OutputBaseFilename=ZhiDaZhuang81858-B-174-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-174.exe
[Files]
Source: "{#BuildRoot}\dist174\ZhiDaZhuang81858-B-174\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-174"; Filename: "{app}\ZhiDaZhuang81858-B-174.exe"
Name: "{autoprograms}\只打庄81858-174"; Filename: "{app}\ZhiDaZhuang81858-B-174.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-174.exe"; Description: "启动只打庄81858-174"; Flags: postinstall nowait skipifsilent
