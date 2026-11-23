#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-134 installer
#endif
#define AppVersion "134.0"
[Setup]
AppId={{81858134-0134-4134-8134-202613480134
AppName=只打庄81858-134
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-134
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-134
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer134
OutputBaseFilename=ZhiDaZhuang81858-B-134-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-134.exe
[Files]
Source: "{#BuildRoot}\dist134\ZhiDaZhuang81858-B-134\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-134"; Filename: "{app}\ZhiDaZhuang81858-B-134.exe"
Name: "{autoprograms}\只打庄81858-134"; Filename: "{app}\ZhiDaZhuang81858-B-134.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-134.exe"; Description: "启动只打庄81858-134"; Flags: postinstall nowait skipifsilent
