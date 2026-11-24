#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-159 installer
#endif
#define AppVersion "159.0"
[Setup]
AppId={{81858159-0159-4159-8159-202615980159
AppName=只打庄81858-159
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-159
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-159
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer159
OutputBaseFilename=ZhiDaZhuang81858-B-159-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-159.exe
[Files]
Source: "{#BuildRoot}\dist159\ZhiDaZhuang81858-B-159\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-159"; Filename: "{app}\ZhiDaZhuang81858-B-159.exe"
Name: "{autoprograms}\只打庄81858-159"; Filename: "{app}\ZhiDaZhuang81858-B-159.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-159.exe"; Description: "启动只打庄81858-159"; Flags: postinstall nowait skipifsilent
