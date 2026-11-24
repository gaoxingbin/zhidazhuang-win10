#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-147 installer
#endif
#define AppVersion "147.0"
[Setup]
AppId={{81858147-0147-4147-8147-202614780147
AppName=只打庄81858-147
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-147
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-147
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer147
OutputBaseFilename=ZhiDaZhuang81858-B-147-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-147.exe
[Files]
Source: "{#BuildRoot}\dist147\ZhiDaZhuang81858-B-147\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-147"; Filename: "{app}\ZhiDaZhuang81858-B-147.exe"
Name: "{autoprograms}\只打庄81858-147"; Filename: "{app}\ZhiDaZhuang81858-B-147.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-147.exe"; Description: "启动只打庄81858-147"; Flags: postinstall nowait skipifsilent
