#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-139 installer
#endif
#define AppVersion "139.0"
[Setup]
AppId={{81858139-0139-4139-8139-202613980139
AppName=只打庄81858-139
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-139
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-139
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer139
OutputBaseFilename=ZhiDaZhuang81858-B-139-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-139.exe
[Files]
Source: "{#BuildRoot}\dist139\ZhiDaZhuang81858-B-139\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-139"; Filename: "{app}\ZhiDaZhuang81858-B-139.exe"
Name: "{autoprograms}\只打庄81858-139"; Filename: "{app}\ZhiDaZhuang81858-B-139.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-139.exe"; Description: "启动只打庄81858-139"; Flags: postinstall nowait skipifsilent
