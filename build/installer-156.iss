#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-156 installer
#endif
#define AppVersion "156.0"
[Setup]
AppId={{81858156-0156-4156-8156-202615680156
AppName=只打庄81858-156
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-156
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-156
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer156
OutputBaseFilename=ZhiDaZhuang81858-B-156-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-156.exe
[Files]
Source: "{#BuildRoot}\dist156\ZhiDaZhuang81858-B-156\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-156"; Filename: "{app}\ZhiDaZhuang81858-B-156.exe"
Name: "{autoprograms}\只打庄81858-156"; Filename: "{app}\ZhiDaZhuang81858-B-156.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-156.exe"; Description: "启动只打庄81858-156"; Flags: postinstall nowait skipifsilent
