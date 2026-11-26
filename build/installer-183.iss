#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-183 installer
#endif
#define AppVersion "183.0"
[Setup]
AppId={{81858183-0183-4183-8183-202618380183
AppName=只打庄81858-183
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-183
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-183
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer183
OutputBaseFilename=ZhiDaZhuang81858-B-183-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-183.exe
[Files]
Source: "{#BuildRoot}\dist183\ZhiDaZhuang81858-B-183\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-183"; Filename: "{app}\ZhiDaZhuang81858-B-183.exe"
Name: "{autoprograms}\只打庄81858-183"; Filename: "{app}\ZhiDaZhuang81858-B-183.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-183.exe"; Description: "启动只打庄81858-183"; Flags: postinstall nowait skipifsilent
