#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-184 installer
#endif
#define AppVersion "184.0"
[Setup]
AppId={{81858184-0184-4184-8184-202618480184
AppName=只打庄81858-184
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-184
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-184
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer184
OutputBaseFilename=ZhiDaZhuang81858-B-184-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-184.exe
[Files]
Source: "{#BuildRoot}\dist184\ZhiDaZhuang81858-B-184\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-184"; Filename: "{app}\ZhiDaZhuang81858-B-184.exe"
Name: "{autoprograms}\只打庄81858-184"; Filename: "{app}\ZhiDaZhuang81858-B-184.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-184.exe"; Description: "启动只打庄81858-184"; Flags: postinstall nowait skipifsilent
