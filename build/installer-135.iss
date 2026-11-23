#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-135 installer
#endif
#define AppVersion "135.0"
[Setup]
AppId={{81858135-0135-4135-8135-202613580135
AppName=只打庄81858-135
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-135
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-135
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer135
OutputBaseFilename=ZhiDaZhuang81858-B-135-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-135.exe
[Files]
Source: "{#BuildRoot}\dist135\ZhiDaZhuang81858-B-135\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-135"; Filename: "{app}\ZhiDaZhuang81858-B-135.exe"
Name: "{autoprograms}\只打庄81858-135"; Filename: "{app}\ZhiDaZhuang81858-B-135.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-135.exe"; Description: "启动只打庄81858-135"; Flags: postinstall nowait skipifsilent
