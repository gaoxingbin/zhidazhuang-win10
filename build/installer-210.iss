#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-210 installer
#endif
#define AppVersion "210.0"
[Setup]
AppId={{81858210-0210-4210-8210-202620080210
AppName=只打庄81858-210
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-210
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-210
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer210
OutputBaseFilename=ZhiDaZhuang81858-B-210-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-210.exe
[Files]
Source: "{#BuildRoot}\dist210\ZhiDaZhuang81858-B-210\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-210"; Filename: "{app}\ZhiDaZhuang81858-B-210.exe"
Name: "{autoprograms}\只打庄81858-210"; Filename: "{app}\ZhiDaZhuang81858-B-210.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-210.exe"; Description: "启动只打庄81858-210"; Flags: postinstall nowait skipifsilent
