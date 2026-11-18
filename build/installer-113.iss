#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-113 installer
#endif
#define AppVersion "113.0"
[Setup]
AppId={{81858113-0113-4113-8113-202611380113
AppName=只打庄81858-113
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-113
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-113
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer113
OutputBaseFilename=ZhiDaZhuang81858-B-113-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-113.exe
[Files]
Source: "{#BuildRoot}\dist113\ZhiDaZhuang81858-B-113\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-113"; Filename: "{app}\ZhiDaZhuang81858-B-113.exe"
Name: "{autoprograms}\只打庄81858-113"; Filename: "{app}\ZhiDaZhuang81858-B-113.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-113.exe"; Description: "启动只打庄81858-113"; Flags: postinstall nowait skipifsilent
