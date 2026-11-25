#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-172 installer
#endif
#define AppVersion "172.0"
[Setup]
AppId={{81858172-0172-4172-8172-202617280172
AppName=只打庄81858-172
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-172
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-172
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer172
OutputBaseFilename=ZhiDaZhuang81858-B-172-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-172.exe
[Files]
Source: "{#BuildRoot}\dist172\ZhiDaZhuang81858-B-172\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-172"; Filename: "{app}\ZhiDaZhuang81858-B-172.exe"
Name: "{autoprograms}\只打庄81858-172"; Filename: "{app}\ZhiDaZhuang81858-B-172.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-172.exe"; Description: "启动只打庄81858-172"; Flags: postinstall nowait skipifsilent
