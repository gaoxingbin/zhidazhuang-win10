#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-213 installer
#endif
#define AppVersion "213.0"
[Setup]
AppId={{81858213-0213-4213-8213-202620080213
AppName=只打庄81858-213
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-213
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-213
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer213
OutputBaseFilename=ZhiDaZhuang81858-B-213-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-213.exe
[Files]
Source: "{#BuildRoot}\dist213\ZhiDaZhuang81858-B-213\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-213"; Filename: "{app}\ZhiDaZhuang81858-B-213.exe"
Name: "{autoprograms}\只打庄81858-213"; Filename: "{app}\ZhiDaZhuang81858-B-213.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-213.exe"; Description: "启动只打庄81858-213"; Flags: postinstall nowait skipifsilent
