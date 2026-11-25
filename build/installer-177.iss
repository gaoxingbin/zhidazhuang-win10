#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-177 installer
#endif
#define AppVersion "177.0"
[Setup]
AppId={{81858177-0177-4177-8177-202617780177
AppName=只打庄81858-177
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-177
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-177
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer177
OutputBaseFilename=ZhiDaZhuang81858-B-177-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-177.exe
[Files]
Source: "{#BuildRoot}\dist177\ZhiDaZhuang81858-B-177\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-177"; Filename: "{app}\ZhiDaZhuang81858-B-177.exe"
Name: "{autoprograms}\只打庄81858-177"; Filename: "{app}\ZhiDaZhuang81858-B-177.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-177.exe"; Description: "启动只打庄81858-177"; Flags: postinstall nowait skipifsilent
