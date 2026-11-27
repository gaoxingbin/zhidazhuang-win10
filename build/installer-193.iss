#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-193 installer
#endif
#define AppVersion "193.0"
[Setup]
AppId={{81858193-0193-4193-8193-202619380193
AppName=只打庄81858-193
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-193
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-193
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer193
OutputBaseFilename=ZhiDaZhuang81858-B-193-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-193.exe
[Files]
Source: "{#BuildRoot}\dist193\ZhiDaZhuang81858-B-193\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-193"; Filename: "{app}\ZhiDaZhuang81858-B-193.exe"
Name: "{autoprograms}\只打庄81858-193"; Filename: "{app}\ZhiDaZhuang81858-B-193.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-193.exe"; Description: "启动只打庄81858-193"; Flags: postinstall nowait skipifsilent
