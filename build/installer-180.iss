#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-180 installer
#endif
#define AppVersion "180.0"
[Setup]
AppId={{81858180-0180-4180-8180-202618080180
AppName=只打庄81858-180
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-180
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-180
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer180
OutputBaseFilename=ZhiDaZhuang81858-B-180-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-180.exe
[Files]
Source: "{#BuildRoot}\dist180\ZhiDaZhuang81858-B-180\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-180"; Filename: "{app}\ZhiDaZhuang81858-B-180.exe"
Name: "{autoprograms}\只打庄81858-180"; Filename: "{app}\ZhiDaZhuang81858-B-180.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-180.exe"; Description: "启动只打庄81858-180"; Flags: postinstall nowait skipifsilent
