#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-129 installer
#endif
#define AppVersion "129.0"
[Setup]
AppId={{81858129-0129-4129-8129-202612980129
AppName=只打庄81858-129
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-129
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-129
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer129
OutputBaseFilename=ZhiDaZhuang81858-B-129-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-129.exe
[Files]
Source: "{#BuildRoot}\dist129\ZhiDaZhuang81858-B-129\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-129"; Filename: "{app}\ZhiDaZhuang81858-B-129.exe"
Name: "{autoprograms}\只打庄81858-129"; Filename: "{app}\ZhiDaZhuang81858-B-129.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-129.exe"; Description: "启动只打庄81858-129"; Flags: postinstall nowait skipifsilent
